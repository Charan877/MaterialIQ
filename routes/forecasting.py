from flask import Blueprint, render_template, request, jsonify
from database import get_db
import pandas as pd
from ml.forecast_engine import build_material_forecast
from ml.data_preparation import load_material_price_series

forecasting_bp = Blueprint('forecasting', __name__, url_prefix='/forecasting')

@forecasting_bp.route('/')
def index():
    conn = get_db()
    
    # 1. Fetch all active materials with trade category, unit and quote counts
    mat_query = """
        SELECT m.id, m.name, m.category, m.unit,
               COUNT(pr.id) as observation_count,
               MIN(pr.recorded_date) as earliest_date,
               MAX(pr.recorded_date) as latest_date,
               SUM(CASE WHEN pr.is_sample = 1 THEN 1 ELSE 0 END) as sample_count,
               SUM(CASE WHEN pr.is_sample = 0 THEN 1 ELSE 0 END) as real_count
        FROM materials m
        LEFT JOIN price_records pr ON m.id = pr.material_id
        WHERE m.is_active = 1
        GROUP BY m.id
        ORDER BY observation_count DESC, m.name ASC;
    """
    materials_rows = conn.execute(mat_query).fetchall()

    MIN_OBSERVATIONS = 12
    assessed_materials = []
    ready_count = 0
    insufficient_count = 0

    for m in materials_rows:
        obs = m['observation_count']
        if obs >= MIN_OBSERVATIONS:
            status = 'Data Ready for Stage 3 Model Training'
            badge_class = 'bg-success'
            ready_count += 1
        elif obs >= 5:
            status = 'Moderate Data (Baseline Models Only)'
            badge_class = 'bg-warning text-dark'
            insufficient_count += 1
        else:
            status = 'Insufficient Data (< 5 quotes)'
            badge_class = 'bg-danger'
            insufficient_count += 1

        assessed_materials.append({
            'id': m['id'],
            'name': m['name'],
            'category': m['category'],
            'unit': m['unit'],
            'count': obs,
            'earliest': m['earliest_date'] or 'None',
            'latest': m['latest_date'] or 'None',
            'sample_count': m['sample_count'],
            'real_count': m['real_count'],
            'status': status,
            'badge_class': badge_class
        })

    # 2. Parse request query parameters for interactive forecasting
    selected_material_id = request.args.get('material_id', type=int)
    # Default to first available material with quotes if not specified
    if not selected_material_id and assessed_materials:
        selected_material_id = assessed_materials[0]['id']

    # Horizon validation: allow 7, 15, 30 days (default 30)
    horizon_days = request.args.get('horizon', default=30, type=int)
    if horizon_days not in (7, 15, 30):
        horizon_days = 30

    # Supplier filter: None = aggregate material level
    selected_supplier_id = request.args.get('supplier_id', default=None, type=int)
    if selected_supplier_id == 0 or selected_supplier_id == -1:
        selected_supplier_id = None

    # Data filter mode: all (include sample) or verified_only
    data_mode = request.args.get('data_mode', default='all')
    include_sample = (data_mode != 'verified_only')

    # Selected model filter for prediction display/chart
    selected_model_param = request.args.get('model', default='best')

    # 3. Fetch suppliers who have quoted for the selected material
    suppliers_for_material = []
    selected_material = None
    if selected_material_id:
        for m in assessed_materials:
            if m['id'] == selected_material_id:
                selected_material = m
                break
        
        sup_query = """
            SELECT DISTINCT s.id, s.name, COUNT(pr.id) as quote_count
            FROM suppliers s
            JOIN price_records pr ON s.id = pr.supplier_id
            WHERE pr.material_id = ?
            GROUP BY s.id
            ORDER BY s.name ASC;
        """
        suppliers_for_material = conn.execute(sup_query, [selected_material_id]).fetchall()

    # 4. Generate forecast using ML engine
    forecast_result = None
    forecast_error = None
    kpi_data = None
    chart_data = None

    if selected_material_id:
        try:
            # First check if we're in verified_only mode with no verified records
            verified_check = load_material_price_series(
                conn, selected_material_id, include_sample=False, supplier_id=selected_supplier_id
            )
            if not include_sample and verified_check['verified_observations'] < 3:
                forecast_error = {
                    'title': 'Insufficient Verified Market Observations',
                    'message': (
                        f"Found {verified_check['verified_observations']} verified quotation(s) for this material. "
                        "The ML engine strictly enforces data integrity and cannot produce a reliable "
                        "real-market forecast without at least 3 verified historical records. "
                        "Switch to 'Sample + Verified Data' to evaluate baseline algorithms in demonstration mode."
                    ),
                    'type': 'warning'
                }
            else:
                forecast_result = build_material_forecast(
                    conn,
                    selected_material_id,
                    horizon_days=horizon_days,
                    include_sample=include_sample,
                    supplier_id=selected_supplier_id
                )

                if forecast_result.get('status') == 'insufficient_data':
                    forecast_error = {
                        'title': 'Insufficient Historical Data',
                        'message': forecast_result.get('message', 'Not enough historical observations to forecast.'),
                        'type': 'info'
                    }
                elif forecast_result.get('status') == 'ok':
                    # Determine best model or user-selected model
                    models_available = sorted(list({f['model'] for f in forecast_result['forecasts']}))
                    eval_data = forecast_result.get('evaluation')
                    best_model_name = eval_data.get('best_model_by_mae') if eval_data else (
                        models_available[0] if models_available else 'Naive (last observed price)'
                    )
                    
                    active_model = best_model_name if selected_model_param == 'best' or selected_model_param not in models_available else selected_model_param

                    # Compute KPIs
                    history = forecast_result.get('history', [])
                    latest_price = history[-1]['price'] if history else 0.0
                    latest_date = history[-1]['date'] if history else None

                    # Filter predictions for active model
                    model_forecasts = [f for f in forecast_result['forecasts'] if f['model'] == active_model]
                    end_prediction = model_forecasts[-1]['predicted_price'] if model_forecasts else latest_price
                    diff = end_prediction - latest_price
                    pct_change = (diff / latest_price * 100.0) if latest_price > 0 else 0.0

                    # Freshness metadata from forecast_result
                    freshness = forecast_result.get('freshness', {})
                    forecast_dates = forecast_result.get('forecast_dates', {})

                    kpi_data = {
                        'latest_price': latest_price,
                        'latest_date': latest_date,
                        'predicted_price': end_prediction,
                        'horizon_days': horizon_days,
                        'diff': diff,
                        'pct_change': pct_change,
                        'active_model': active_model,
                        'best_model': best_model_name,
                        'models_available': models_available,
                        'historical_count': forecast_result['dataset']['raw_observations'],
                        'unique_dates': forecast_result['dataset']['unique_dates'],
                        'sample_observations': forecast_result['dataset']['sample_observations'],
                        'verified_observations': forecast_result['dataset']['verified_observations'],
                        'data_origin': forecast_result['dataset']['data_origin'],
                        'aggregation': forecast_result['dataset']['aggregation'],
                        'training_obs': eval_data.get('training_observations') if eval_data else None,
                        'testing_obs': eval_data.get('testing_observations') if eval_data else None,
                        # Freshness & date integrity fields
                        'freshness_status': freshness.get('status', 'FRESH'),
                        'days_since_latest': freshness.get('days_since_latest'),
                        'current_date': freshness.get('current_date'),
                        'freshness_message': freshness.get('message'),
                        'freshness_threshold': freshness.get('threshold_days', 30),
                        'forecast_start_date': forecast_dates.get('forecast_start_date'),
                        'forecast_end_date': forecast_dates.get('forecast_end_date'),
                        'projection_type': forecast_dates.get('projection_type', 'historical_origin'),
                    }

                    # Prepare JSON Chart Data for Chart.js
                    hist_labels = [h['date'] for h in history]
                    hist_prices = [h['price'] for h in history]

                    # Prediction dates
                    pred_dates = [f['date'] for f in model_forecasts]
                    
                    # Group predictions by model
                    model_series = {}
                    for f in forecast_result['forecasts']:
                        mname = f['model']
                        if mname not in model_series:
                            model_series[mname] = []
                        model_series[mname].append(f['predicted_price'])

                    chart_data = {
                        'history_dates': hist_labels,
                        'history_prices': hist_prices,
                        'pred_dates': pred_dates,
                        'models': model_series,
                        'active_model': active_model,
                        'boundary_date': latest_date,
                        'boundary_price': latest_price,
                        'unit': forecast_result['dataset'].get('unit') or 'unit'
                    }

        except Exception as e:
            forecast_error = {
                'title': 'Forecasting Engine Calculation Error',
                'message': str(e),
                'type': 'danger'
            }

    conn.close()

    return render_template(
        'forecasting/index.html',
        materials=assessed_materials,
        selected_material_id=selected_material_id,
        selected_material=selected_material,
        suppliers_for_material=suppliers_for_material,
        selected_supplier_id=selected_supplier_id,
        horizon_days=horizon_days,
        data_mode=data_mode,
        selected_model=selected_model_param,
        forecast_result=forecast_result,
        forecast_error=forecast_error,
        kpi_data=kpi_data,
        chart_data=chart_data,
        ready_count=ready_count,
        insufficient_count=insufficient_count,
        min_threshold=MIN_OBSERVATIONS
    )

@forecasting_bp.route('/api/forecast')
def api_forecast():
    """JSON API endpoint for programmatic forecast queries."""
    material_id = request.args.get('material_id', type=int)
    if not material_id:
        return jsonify({'status': 'error', 'message': 'material_id query parameter is required.'}), 400

    horizon_days = request.args.get('horizon', default=30, type=int)
    if horizon_days not in (7, 15, 30):
        horizon_days = 30

    supplier_id = request.args.get('supplier_id', default=None, type=int)
    if supplier_id == 0 or supplier_id == -1:
        supplier_id = None

    include_sample = request.args.get('include_sample', default='true').lower() in ('true', '1', 'yes')

    conn = get_db()
    try:
        result = build_material_forecast(
            conn,
            material_id,
            horizon_days=horizon_days,
            include_sample=include_sample,
            supplier_id=supplier_id
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
    finally:
        conn.close()
