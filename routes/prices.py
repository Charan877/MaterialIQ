from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db
from datetime import date

prices_bp = Blueprint('prices', __name__, url_prefix='/prices')

SOURCE_TYPES = ['Quotation', 'Invoice', 'Price List', 'Phone Inquiry', 'Website', 'Public Indicative Price', 'Other']

@prices_bp.route('/')
def index():
    material_id = request.args.get('material_id', type=int)
    supplier_id = request.args.get('supplier_id', type=int)
    source_type = request.args.get('source_type', '').strip()
    from_date = request.args.get('from_date', '').strip()
    to_date = request.args.get('to_date', '').strip()
    data_type = request.args.get('data_type', '').strip() # 'all', 'sample', 'real', 'indicative', 'verified'

    conn = get_db()
    cursor = conn.cursor()

    query = """
        SELECT pr.*, 
               m.name as material_name, m.category as material_category, m.unit as material_unit,
               s.name as supplier_name, s.location as supplier_location
        FROM price_records pr
        JOIN materials m ON pr.material_id = m.id
        LEFT JOIN suppliers s ON pr.supplier_id = s.id
        WHERE 1=1
    """
    params = []

    if material_id:
        query += " AND pr.material_id = ?"
        params.append(material_id)

    if supplier_id:
        query += " AND pr.supplier_id = ?"
        params.append(supplier_id)

    if source_type:
        query += " AND pr.source_type = ?"
        params.append(source_type)

    if from_date:
        query += " AND pr.recorded_date >= ?"
        params.append(from_date)

    if to_date:
        query += " AND pr.recorded_date <= ?"
        params.append(to_date)

    if data_type == 'sample':
        query += " AND pr.is_sample = 1"
    elif data_type == 'real':
        query += " AND pr.is_sample = 0"
    elif data_type == 'indicative':
        query += " AND pr.data_origin = 'indicative'"
    elif data_type == 'verified':
        query += " AND (pr.data_origin = 'verified' OR (pr.is_sample = 0 AND pr.data_origin != 'indicative'))"

    query += " ORDER BY pr.recorded_date DESC, pr.id DESC;"
    records = cursor.execute(query, params).fetchall()

    # Dropdown lists
    cursor.execute("SELECT id, name, category, unit FROM materials WHERE is_active = 1 ORDER BY category, name;")
    materials = cursor.fetchall()

    cursor.execute("SELECT id, name FROM suppliers WHERE is_active = 1 ORDER BY name;")
    suppliers = cursor.fetchall()

    conn.close()

    return render_template(
        'prices/index.html',
        records=records,
        materials=materials,
        suppliers=suppliers,
        source_types=SOURCE_TYPES,
        selected_material_id=material_id,
        selected_supplier_id=supplier_id,
        selected_source=source_type,
        from_date=from_date,
        to_date=to_date,
        data_type=data_type
    )

@prices_bp.route('/new', methods=['GET', 'POST'])
def new():
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        material_id = request.form.get('material_id', type=int)
        supplier_id = request.form.get('supplier_id', type=int)
        price_raw = request.form.get('price', '').strip()
        recorded_date = request.form.get('recorded_date', '').strip() or date.today().isoformat()
        source_type = request.form.get('source_type', 'Quotation').strip()
        notes = request.form.get('notes', '').strip()
        is_sample = 1 if request.form.get('is_sample') else 0

        errors = []
        if not material_id:
            errors.append("Please select a material.")

        try:
            price = float(price_raw)
            if price <= 0:
                errors.append("Price must be a positive number.")
        except (ValueError, TypeError):
            errors.append("Please enter a valid numeric price.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            cursor.execute("SELECT id, name, unit FROM materials WHERE is_active = 1 ORDER BY name;")
            materials = cursor.fetchall()
            cursor.execute("SELECT id, name FROM suppliers WHERE is_active = 1 ORDER BY name;")
            suppliers = cursor.fetchall()
            conn.close()
            return render_template('prices/form.html', action='New', record=request.form, materials=materials, suppliers=suppliers, source_types=SOURCE_TYPES)

        # Get material's official unit
        cursor.execute("SELECT unit FROM materials WHERE id = ?;", (material_id,))
        mat_row = cursor.fetchone()
        unit = mat_row['unit'] if mat_row else 'unit'

        cursor.execute("""
            INSERT INTO price_records (material_id, supplier_id, price, unit, recorded_date, source_type, notes, is_sample)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (material_id, supplier_id, price, unit, recorded_date, source_type, notes, is_sample))
        conn.commit()
        conn.close()

        flash("Price quotation recorded successfully.", 'success')
        return redirect(url_for('prices.index'))

    # Pre-selection if passed via query params
    pre_material_id = request.args.get('material_id', type=int)
    pre_supplier_id = request.args.get('supplier_id', type=int)

    cursor.execute("SELECT id, name, unit FROM materials WHERE is_active = 1 ORDER BY name;")
    materials = cursor.fetchall()
    cursor.execute("SELECT id, name FROM suppliers WHERE is_active = 1 ORDER BY name;")
    suppliers = cursor.fetchall()
    conn.close()

    default_record = {
        'material_id': pre_material_id,
        'supplier_id': pre_supplier_id,
        'recorded_date': date.today().isoformat(),
        'source_type': 'Quotation',
        'is_sample': 0
    }

    return render_template('prices/form.html', action='New', record=default_record, materials=materials, suppliers=suppliers, source_types=SOURCE_TYPES)

@prices_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
def edit(id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM price_records WHERE id = ?;", (id,))
    record = cursor.fetchone()
    if not record:
        flash("Price record not found.", "danger")
        conn.close()
        return redirect(url_for('prices.index'))

    if request.method == 'POST':
        material_id = request.form.get('material_id', type=int)
        supplier_id = request.form.get('supplier_id', type=int)
        price_raw = request.form.get('price', '').strip()
        recorded_date = request.form.get('recorded_date', '').strip()
        source_type = request.form.get('source_type', 'Quotation').strip()
        notes = request.form.get('notes', '').strip()
        is_sample = 1 if request.form.get('is_sample') else 0

        errors = []
        if not material_id:
            errors.append("Please select a material.")

        try:
            price = float(price_raw)
            if price <= 0:
                errors.append("Price must be greater than zero.")
        except (ValueError, TypeError):
            errors.append("Please enter a valid price.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            cursor.execute("SELECT id, name, unit FROM materials WHERE is_active = 1 ORDER BY name;")
            materials = cursor.fetchall()
            cursor.execute("SELECT id, name FROM suppliers WHERE is_active = 1 ORDER BY name;")
            suppliers = cursor.fetchall()
            conn.close()
            return render_template('prices/form.html', action='Edit', record=request.form, materials=materials, suppliers=suppliers, source_types=SOURCE_TYPES)

        cursor.execute("SELECT unit FROM materials WHERE id = ?;", (material_id,))
        mat_row = cursor.fetchone()
        unit = mat_row['unit'] if mat_row else record['unit']

        cursor.execute("""
            UPDATE price_records 
            SET material_id = ?, supplier_id = ?, price = ?, unit = ?, recorded_date = ?, source_type = ?, notes = ?, is_sample = ?
            WHERE id = ?;
        """, (material_id, supplier_id, price, unit, recorded_date, source_type, notes, is_sample, id))
        conn.commit()
        conn.close()

        flash("Price record updated successfully.", 'success')
        return redirect(url_for('prices.index'))

    cursor.execute("SELECT id, name, unit FROM materials WHERE is_active = 1 ORDER BY name;")
    materials = cursor.fetchall()
    cursor.execute("SELECT id, name FROM suppliers WHERE is_active = 1 ORDER BY name;")
    suppliers = cursor.fetchall()
    conn.close()

    return render_template('prices/form.html', action='Edit', record=record, materials=materials, suppliers=suppliers, source_types=SOURCE_TYPES)

@prices_bp.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM price_records WHERE id = ?;", (id,))
    conn.commit()
    conn.close()
    flash("Price quotation record was deleted.", 'info')
    return redirect(url_for('prices.index'))
