from flask import Blueprint, render_template
from database import get_db
import pandas as pd

forecasting_bp = Blueprint('forecasting', __name__, url_prefix='/forecasting')

@forecasting_bp.route('/')
def index():
    conn = get_db()
    
    # Assess all materials for forecasting data readiness
    query = """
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
    materials_readiness = conn.execute(query).fetchall()
    conn.close()

    # Minimum threshold of observations for time-series forecasting in Stage 3
    MIN_OBSERVATIONS = 12

    assessed_materials = []
    ready_count = 0
    insufficient_count = 0

    for m in materials_readiness:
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

    return render_template(
        'forecasting/index.html',
        materials=assessed_materials,
        ready_count=ready_count,
        insufficient_count=insufficient_count,
        min_threshold=MIN_OBSERVATIONS
    )
