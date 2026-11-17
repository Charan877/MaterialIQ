from flask import Blueprint, render_template, jsonify
from database import get_db
import pandas as pd

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()

    # Core metric counts
    cursor.execute("SELECT COUNT(*) FROM materials WHERE is_active = 1;")
    total_materials = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM suppliers WHERE is_active = 1;")
    total_suppliers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM price_records;")
    total_price_records = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM project_estimates;")
    total_estimates = cursor.fetchone()[0]

    # Recent price records (latest 8)
    cursor.execute("""
        SELECT pr.id, pr.price, pr.unit, pr.currency, pr.recorded_date, pr.source_type, pr.is_sample,
               m.id as material_id, m.name as material_name, m.category as material_category, m.image_path,
               s.id as supplier_id, s.name as supplier_name
        FROM price_records pr
        JOIN materials m ON pr.material_id = m.id
        LEFT JOIN suppliers s ON pr.supplier_id = s.id
        ORDER BY pr.recorded_date DESC, pr.id DESC
        LIMIT 8;
    """)
    recent_prices = cursor.fetchall()

    # Latest active project estimate
    cursor.execute("""
        SELECT id, project_name, client_name, total_cost, status, created_at
        FROM project_estimates
        ORDER BY created_at DESC, id DESC
        LIMIT 1;
    """)
    latest_estimate = cursor.fetchone()

    # Price movement analysis across materials using Pandas
    df_prices = pd.read_sql_query("""
        SELECT pr.material_id, m.name as material_name, m.category, pr.price, pr.unit, pr.recorded_date,
               s.name as supplier_name
        FROM price_records pr
        JOIN materials m ON pr.material_id = m.id
        LEFT JOIN suppliers s ON pr.supplier_id = s.id
        ORDER BY pr.material_id, pr.recorded_date ASC, pr.id ASC;
    """, conn)

    increased_materials = []
    decreased_materials = []
    insufficient_data_materials = []

    if not df_prices.empty:
        # Group by material_id
        for mat_id, group in df_prices.groupby('material_id'):
            mat_name = group['material_name'].iloc[0]
            category = group['category'].iloc[0]
            unit = group['unit'].iloc[0]
            obs_count = len(group)

            if obs_count < 2:
                insufficient_data_materials.append({
                    'id': mat_id,
                    'name': mat_name,
                    'category': category,
                    'count': obs_count
                })
            else:
                prev_price = float(group['price'].iloc[-2])
                latest_price = float(group['price'].iloc[-1])
                diff = latest_price - prev_price
                pct_change = (diff / prev_price) * 100 if prev_price > 0 else 0

                item_summary = {
                    'id': mat_id,
                    'name': mat_name,
                    'category': category,
                    'unit': unit,
                    'prev_price': prev_price,
                    'latest_price': latest_price,
                    'diff': diff,
                    'pct_change': pct_change,
                    'last_date': group['recorded_date'].iloc[-1],
                    'supplier': group['supplier_name'].iloc[-1]
                }

                if diff > 0.001:
                    increased_materials.append(item_summary)
                elif diff < -0.001:
                    decreased_materials.append(item_summary)

    # Sort increases by highest percentage change
    increased_materials.sort(key=lambda x: x['pct_change'], reverse=True)

    # Category distribution for chart
    cursor.execute("""
        SELECT category, COUNT(*) as count 
        FROM materials 
        WHERE is_active = 1 
        GROUP BY category 
        ORDER BY count DESC;
    """)
    category_data = cursor.fetchall()

    conn.close()

    return render_template(
        'dashboard.html',
        total_materials=total_materials,
        total_suppliers=total_suppliers,
        total_price_records=total_price_records,
        total_estimates=total_estimates,
        latest_estimate=latest_estimate,
        recent_prices=recent_prices,
        increased_materials=increased_materials,
        decreased_materials=decreased_materials,
        insufficient_data_materials=insufficient_data_materials,
        category_data=category_data
    )

@dashboard_bp.route('/api/dashboard/trend')
def dashboard_trend_api():
    """Return top 3 most frequently quoted materials with their historical price series for dashboard chart."""
    conn = get_db()
    # Find top 3 materials by quotation count
    query = """
        SELECT m.id, m.name, m.unit, COUNT(pr.id) as quote_count
        FROM materials m
        JOIN price_records pr ON m.id = pr.material_id
        GROUP BY m.id
        ORDER BY quote_count DESC
        LIMIT 3;
    """
    top_materials = conn.execute(query).fetchall()

    datasets = []
    # Refined architectural palette: Forest Green, Champagne Brass, Slate Blue, Muted Terracotta
    colors = ['#1b4931', '#96723c', '#2b4c7e', '#9e2a2b']

    for idx, mat in enumerate(top_materials):
        quotes = conn.execute("""
            SELECT recorded_date, AVG(price) as avg_price
            FROM price_records
            WHERE material_id = ?
            GROUP BY recorded_date
            ORDER BY recorded_date ASC;
        """, (mat['id'],)).fetchall()

        datasets.append({
            'label': f"{mat['name']} ({mat['unit']})",
            'data': [{'x': q['recorded_date'], 'y': round(q['avg_price'], 2)} for q in quotes],
            'borderColor': colors[idx % len(colors)],
            'backgroundColor': colors[idx % len(colors)] + '20',
            'tension': 0.3
        })

    conn.close()
    return jsonify({'datasets': datasets})
