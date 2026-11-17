from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database import get_db
import pandas as pd

materials_bp = Blueprint('materials', __name__, url_prefix='/materials')

CATEGORIES = [
    'Granite',
    'Marble',
    'Quartz & Engineered Stone',
    'Plywood',
    'MDF Boards',
    'Laminates',
    'Tiles',
    'Hardware',
    'Paints & Finishes',
    'Sanitaryware',
    'Glass',
    'Lighting',
    'Other Interior Materials'
]

UNITS = ['sq.ft', 'sheet', 'piece', 'pair', 'liter', 'kg', 'box', 'meter', 'bundle']

@materials_bp.route('/')
def index():
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    origin = request.args.get('origin', '').strip()

    conn = get_db()
    cursor = conn.cursor()

    query = """
        SELECT m.*, 
               COUNT(pr.id) as quote_count,
               MAX(pr.recorded_date) as last_quote_date,
               (
                   SELECT pr2.price 
                   FROM price_records pr2 
                   WHERE pr2.material_id = m.id 
                   ORDER BY pr2.recorded_date DESC, pr2.id DESC 
                   LIMIT 1
               ) as latest_price
        FROM materials m
        LEFT JOIN price_records pr ON m.id = pr.material_id
        WHERE m.is_active = 1
    """
    params = []

    if search:
        query += " AND (m.name LIKE ? OR m.brand LIKE ? OR m.specification LIKE ?)"
        wildcard = f"%{search}%"
        params.extend([wildcard, wildcard, wildcard])

    if category:
        query += " AND m.category = ?"
        params.append(category)

    if origin:
        query += " AND m.data_origin = ?"
        params.append(origin)

    query += " GROUP BY m.id ORDER BY m.category ASC, m.name ASC;"
    materials = cursor.execute(query, params).fetchall()

    conn.close()
    return render_template(
        'materials/index.html',
        materials=materials,
        categories=CATEGORIES,
        selected_category=category,
        selected_origin=origin,
        search=search
    )

@materials_bp.route('/<int:id>')
def view(id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM materials WHERE id = ?;", (id,))
    material = cursor.fetchone()
    if not material:
        flash("Material not found.", "danger")
        conn.close()
        return redirect(url_for('materials.index'))

    # Fetch price history with suppliers
    cursor.execute("""
        SELECT pr.*, s.name as supplier_name, s.location as supplier_location
        FROM price_records pr
        LEFT JOIN suppliers s ON pr.supplier_id = s.id
        WHERE pr.material_id = ?
        ORDER BY pr.recorded_date DESC, pr.id DESC;
    """, (id,))
    price_records = cursor.fetchall()

    # Calculate statistics with Pandas
    stats = {
        'count': 0,
        'min_price': None,
        'max_price': None,
        'avg_price': None,
        'latest_price': None,
        'prev_price': None,
        'price_diff': None,
        'pct_change': None
    }

    if price_records:
        df = pd.DataFrame([dict(r) for r in price_records])
        stats['count'] = len(df)
        stats['min_price'] = round(df['price'].min(), 2)
        stats['max_price'] = round(df['price'].max(), 2)
        stats['avg_price'] = round(df['price'].mean(), 2)
        stats['latest_price'] = round(df['price'].iloc[0], 2)

        if len(df) > 1:
            stats['prev_price'] = round(df['price'].iloc[1], 2)
            diff = stats['latest_price'] - stats['prev_price']
            stats['price_diff'] = round(diff, 2)
            stats['pct_change'] = round((diff / stats['prev_price']) * 100, 2) if stats['prev_price'] > 0 else 0

    conn.close()
    return render_template(
        'materials/view.html',
        material=material,
        price_records=price_records,
        stats=stats
    )

@materials_bp.route('/new', methods=['GET', 'POST'])
def new():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        brand = request.form.get('brand', '').strip()
        specification = request.form.get('specification', '').strip()
        unit = request.form.get('unit', '').strip()
        finish = request.form.get('finish', '').strip()
        dimensions = request.form.get('dimensions', '').strip()
        description = request.form.get('description', '').strip()

        # Validation
        errors = []
        if not name:
            errors.append("Material name is required.")
        if not category:
            errors.append("Category is required.")
        if not unit:
            errors.append("Unit of measurement is required.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('materials/form.html', action='New', material=request.form, categories=CATEGORIES, units=UNITS)

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO materials (name, category, brand, specification, unit, finish, dimensions, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (name, category, brand, specification, unit, finish or None, dimensions or None, description))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()

        flash(f"Material '{name}' was successfully added.", 'success')
        return redirect(url_for('materials.view', id=new_id))

    return render_template('materials/form.html', action='New', material={}, categories=CATEGORIES, units=UNITS)

@materials_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
def edit(id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM materials WHERE id = ?;", (id,))
    material = cursor.fetchone()
    if not material:
        flash("Material not found.", "danger")
        conn.close()
        return redirect(url_for('materials.index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        brand = request.form.get('brand', '').strip()
        specification = request.form.get('specification', '').strip()
        unit = request.form.get('unit', '').strip()
        finish = request.form.get('finish', '').strip()
        dimensions = request.form.get('dimensions', '').strip()
        description = request.form.get('description', '').strip()

        errors = []
        if not name:
            errors.append("Material name is required.")
        if not category:
            errors.append("Category is required.")
        if not unit:
            errors.append("Unit is required.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            conn.close()
            return render_template('materials/form.html', action='Edit', material=request.form, categories=CATEGORIES, units=UNITS)

        cursor.execute("""
            UPDATE materials 
            SET name = ?, category = ?, brand = ?, specification = ?, unit = ?, finish = ?, dimensions = ?, description = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?;
        """, (name, category, brand, specification, unit, finish or None, dimensions or None, description, id))
        conn.commit()
        conn.close()

        flash(f"Material '{name}' was updated successfully.", 'success')
        return redirect(url_for('materials.view', id=id))

    conn.close()
    return render_template('materials/form.html', action='Edit', material=material, categories=CATEGORIES, units=UNITS)

@materials_bp.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM materials WHERE id = ?;", (id,))
    row = cursor.fetchone()
    if row:
        mat_name = row['name']
        cursor.execute("DELETE FROM materials WHERE id = ?;", (id,))
        conn.commit()
        flash(f"Material '{mat_name}' and its associated records were removed.", 'info')
    conn.close()
    return redirect(url_for('materials.index'))

@materials_bp.route('/api/<int:id>/latest-price')
def latest_price(id):
    """API helper to fetch material unit and latest price for project estimator."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.id, m.name, m.unit, 
               (SELECT pr.price FROM price_records pr WHERE pr.material_id = m.id ORDER BY pr.recorded_date DESC, pr.id DESC LIMIT 1) as latest_price
        FROM materials m
        WHERE m.id = ?;
    """, (id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return jsonify({
            'success': True,
            'id': row['id'],
            'name': row['name'],
            'unit': row['unit'],
            'latest_price': row['latest_price'] or 0.0
        })
    return jsonify({'success': False, 'message': 'Material not found'}), 404
