from flask import Blueprint, render_template, request, jsonify
from database import get_db
import pandas as pd
import numpy as np

analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@analytics_bp.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()

    # Materials for selection dropdown
    cursor.execute("""
        SELECT m.id, m.name, m.category, m.unit, COUNT(pr.id) as quote_count
        FROM materials m
        JOIN price_records pr ON m.id = pr.material_id
        GROUP BY m.id
        ORDER BY quote_count DESC, m.name ASC;
    """)
    materials_with_data = cursor.fetchall()

    if not materials_with_data:
        # Fallback if no prices
        cursor.execute("SELECT id, name, category, unit FROM materials ORDER BY name ASC;")
        all_materials = cursor.fetchall()
        conn.close()
        return render_template(
            'analytics/index.html',
            materials=all_materials,
            selected_material=None,
            stats={},
            supplier_comparisons=[],
            suppliers=[],
            has_data=False
        )

    # Selected material (defaults to first material with most quotes)
    selected_mat_id = request.args.get('material_id', type=int) or materials_with_data[0]['id']
    selected_sup_id = request.args.get('supplier_id', type=int) or None
    from_date = request.args.get('from_date', '').strip()
    to_date = request.args.get('to_date', '').strip()

    # Suppliers for this material
    cursor.execute("""
        SELECT DISTINCT s.id, s.name
        FROM suppliers s
        JOIN price_records pr ON s.id = pr.supplier_id
        WHERE pr.material_id = ?
        ORDER BY s.name;
    """, (selected_mat_id,))
    suppliers_for_mat = cursor.fetchall()

    # Fetch selected material details
    cursor.execute("SELECT * FROM materials WHERE id = ?;", (selected_mat_id,))
    selected_material = cursor.fetchone()

    # Query historical prices using Pandas for analytical calculations
    query = """
        SELECT pr.id, pr.price, pr.unit, pr.recorded_date, pr.source_type, pr.is_sample,
               s.id as supplier_id, s.name as supplier_name, s.location as supplier_location
        FROM price_records pr
        LEFT JOIN suppliers s ON pr.supplier_id = s.id
        WHERE pr.material_id = ?
    """
    params = [selected_mat_id]

    if selected_sup_id:
        query += " AND pr.supplier_id = ?"
        params.append(selected_sup_id)

    if from_date:
        query += " AND pr.recorded_date >= ?"
        params.append(from_date)

    if to_date:
        query += " AND pr.recorded_date <= ?"
        params.append(to_date)

    query += " ORDER BY pr.recorded_date ASC, pr.id ASC;"

    df = pd.read_sql_query(query, conn, params=params)

    stats = {
        'count': 0,
        'min_price': 0,
        'max_price': 0,
        'avg_price': 0,
        'std_dev': 0,
        'latest_price': 0,
        'latest_date': 'N/A',
        'prev_price': 0,
        'diff': 0,
        'pct_change': 0,
        'trend': 'stable'
    }

    timeline_labels = []
    timeline_prices = []
    supplier_series = {}

    if not df.empty:
        stats['count'] = int(len(df))
        stats['min_price'] = round(float(df['price'].min()), 2)
        stats['max_price'] = round(float(df['price'].max()), 2)
        stats['avg_price'] = round(float(df['price'].mean()), 2)
        stats['std_dev'] = round(float(df['price'].std()), 2) if len(df) > 1 else 0.0

        stats['latest_price'] = round(float(df['price'].iloc[-1]), 2)
        stats['latest_date'] = df['recorded_date'].iloc[-1]

        if len(df) >= 2:
            stats['prev_price'] = round(float(df['price'].iloc[-2]), 2)
            stats['diff'] = round(stats['latest_price'] - stats['prev_price'], 2)
            if stats['prev_price'] > 0:
                stats['pct_change'] = round((stats['diff'] / stats['prev_price']) * 100, 2)
            if stats['diff'] > 0.001:
                stats['trend'] = 'up'
            elif stats['diff'] < -0.001:
                stats['trend'] = 'down'
            else:
                stats['trend'] = 'stable'
        else:
            stats['prev_price'] = stats['latest_price']
            stats['diff'] = 0.0
            stats['pct_change'] = 0.0

        # Timeline chart data (date aggregated)
        date_df = df.groupby('recorded_date')['price'].mean().reset_index()
        timeline_labels = date_df['recorded_date'].tolist()
        timeline_prices = [round(float(p), 2) for p in date_df['price'].tolist()]

    # Supplier comparison analysis for this material (across all suppliers regardless of single supplier filter)
    sup_comp_query = """
        SELECT pr.supplier_id, s.name as supplier_name, s.location,
               pr.price, pr.recorded_date, pr.source_type
        FROM price_records pr
        JOIN suppliers s ON pr.supplier_id = s.id
        WHERE pr.material_id = ?
        ORDER BY pr.recorded_date ASC, pr.id ASC;
    """
    df_sup = pd.read_sql_query(sup_comp_query, conn, params=[selected_mat_id])

    supplier_comparisons = []
    comp_labels = []
    comp_latest_prices = []
    comp_avg_prices = []

    if not df_sup.empty:
        for sup_id, group in df_sup.groupby('supplier_id'):
            s_name = group['supplier_name'].iloc[0]
            s_loc = group['location'].iloc[0]
            latest_quote = group.iloc[-1]
            s_latest = round(float(latest_quote['price']), 2)
            s_min = round(float(group['price'].min()), 2)
            s_max = round(float(group['price'].max()), 2)
            s_avg = round(float(group['price'].mean()), 2)
            s_count = len(group)

            supplier_comparisons.append({
                'supplier_id': sup_id,
                'supplier_name': s_name,
                'location': s_loc,
                'latest_price': s_latest,
                'latest_date': latest_quote['recorded_date'],
                'source_type': latest_quote['source_type'],
                'min_price': s_min,
                'max_price': s_max,
                'avg_price': s_avg,
                'quote_count': s_count,
                'is_lowest': False
            })

        # Mark lowest supplier
        if supplier_comparisons:
            min_latest = min(sc['latest_price'] for sc in supplier_comparisons)
            for sc in supplier_comparisons:
                if sc['latest_price'] == min_latest:
                    sc['is_lowest'] = True
                    break

            supplier_comparisons.sort(key=lambda x: x['latest_price'])

            for sc in supplier_comparisons:
                comp_labels.append(sc['supplier_name'])
                comp_latest_prices.append(sc['latest_price'])
                comp_avg_prices.append(sc['avg_price'])

    conn.close()

    return render_template(
        'analytics/index.html',
        materials=materials_with_data,
        selected_material=selected_material,
        suppliers=suppliers_for_mat,
        selected_supplier_id=selected_sup_id,
        from_date=from_date,
        to_date=to_date,
        stats=stats,
        timeline_labels=timeline_labels,
        timeline_prices=timeline_prices,
        supplier_comparisons=supplier_comparisons,
        comp_labels=comp_labels,
        comp_latest_prices=comp_latest_prices,
        comp_avg_prices=comp_avg_prices,
        has_data=not df.empty
    )

@analytics_bp.route('/api/chart-data')
def chart_data_api():
    """Dynamic API for chart filtering without page reload."""
    material_id = request.args.get('material_id', type=int)
    supplier_id = request.args.get('supplier_id', type=int) or None
    from_date = request.args.get('from_date', '').strip()
    to_date = request.args.get('to_date', '').strip()

    if not material_id:
        return jsonify({'error': 'Material ID required'}), 400

    conn = get_db()
    query = """
        SELECT pr.price, pr.recorded_date, s.name as supplier_name
        FROM price_records pr
        LEFT JOIN suppliers s ON pr.supplier_id = s.id
        WHERE pr.material_id = ?
    """
    params = [material_id]
    if supplier_id:
        query += " AND pr.supplier_id = ?"
        params.append(supplier_id)
    if from_date:
        query += " AND pr.recorded_date >= ?"
        params.append(from_date)
    if to_date:
        query += " AND pr.recorded_date <= ?"
        params.append(to_date)

    query += " ORDER BY pr.recorded_date ASC;"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    if df.empty:
        return jsonify({'labels': [], 'prices': [], 'message': 'No data in range'})

    date_df = df.groupby('recorded_date')['price'].mean().reset_index()
    return jsonify({
        'labels': date_df['recorded_date'].tolist(),
        'prices': [round(float(p), 2) for p in date_df['price'].tolist()]
    })
