from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database import get_db

calculator_bp = Blueprint('calculator', __name__, url_prefix='/calculator')

@calculator_bp.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT pe.*, COUNT(ei.id) as item_count
        FROM project_estimates pe
        LEFT JOIN estimate_items ei ON pe.id = ei.estimate_id
        GROUP BY pe.id
        ORDER BY pe.created_at DESC;
    """)
    estimates = cursor.fetchall()
    conn.close()

    return render_template('calculator/index.html', estimates=estimates)

@calculator_bp.route('/new', methods=['GET', 'POST'])
def new():
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        project_name = request.form.get('project_name', '').strip()
        client_name = request.form.get('client_name', '').strip()
        location = request.form.get('location', '').strip()
        status = request.form.get('status', 'Draft').strip()
        notes = request.form.get('notes', '').strip()

        material_ids = request.form.getlist('material_id[]')
        supplier_ids = request.form.getlist('supplier_id[]')
        quantities = request.form.getlist('quantity[]')
        unit_prices = request.form.getlist('unit_price[]')
        item_notes = request.form.getlist('item_notes[]')

        errors = []
        if not project_name:
            errors.append("Project Name is required.")

        if not material_ids or len(material_ids) == 0:
            errors.append("Please include at least one material in the estimate.")

        parsed_items = []
        total_estimate_cost = 0.0

        for i in range(len(material_ids)):
            try:
                m_id = int(material_ids[i])
                s_id = int(supplier_ids[i]) if supplier_ids and i < len(supplier_ids) and supplier_ids[i] else None
                qty = float(quantities[i])
                u_price = float(unit_prices[i])

                if qty <= 0:
                    errors.append(f"Row {i+1}: Quantity must be greater than zero.")
                if u_price <= 0:
                    errors.append(f"Row {i+1}: Unit price must be greater than zero.")

                item_total = round(qty * u_price, 2)
                total_estimate_cost += item_total

                # Verify material exists and fetch unit
                cursor.execute("SELECT unit FROM materials WHERE id = ?;", (m_id,))
                mat_row = cursor.fetchone()
                if not mat_row:
                    errors.append(f"Row {i+1}: Selected material does not exist.")
                    continue
                m_unit = mat_row['unit']

                # Validate supplier if provided
                if s_id:
                    cursor.execute("SELECT id FROM suppliers WHERE id = ?;", (s_id,))
                    if not cursor.fetchone():
                        s_id = None

                parsed_items.append({
                    'material_id': m_id,
                    'supplier_id': s_id,
                    'quantity': qty,
                    'unit': m_unit,
                    'unit_price': u_price,
                    'total_price': item_total,
                    'notes': item_notes[i] if i < len(item_notes) else ''
                })
            except (ValueError, TypeError, IndexError) as e:
                errors.append(f"Row {i+1}: Invalid quantity or price format.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            cursor.execute("SELECT id, name, category, unit FROM materials WHERE is_active = 1 ORDER BY category, name;")
            materials = cursor.fetchall()
            cursor.execute("SELECT id, name FROM suppliers WHERE is_active = 1 ORDER BY name;")
            suppliers = cursor.fetchall()
            conn.close()
            return render_template('calculator/create.html', materials=materials, suppliers=suppliers, form_data=request.form)

        # Save estimate to database
        cursor.execute("""
            INSERT INTO project_estimates (project_name, client_name, location, status, notes, total_cost)
            VALUES (?, ?, ?, ?, ?, ?);
        """, (project_name, client_name, location, status, notes, round(total_estimate_cost, 2)))
        estimate_id = cursor.lastrowid

        for item in parsed_items:
            cursor.execute("""
                INSERT INTO estimate_items (estimate_id, material_id, supplier_id, quantity, unit, unit_price, total_price, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """, (estimate_id, item['material_id'], item['supplier_id'], item['quantity'], item['unit'], item['unit_price'], item['total_price'], item['notes']))

        conn.commit()
        conn.close()

        flash(f"Project estimate '{project_name}' created successfully!", 'success')
        return redirect(url_for('calculator.view', id=estimate_id))

    # Fetch materials and suppliers for selection
    cursor.execute("""
        SELECT m.id, m.name, m.category, m.unit, m.specification,
               (
                   SELECT pr.price 
                   FROM price_records pr 
                   WHERE pr.material_id = m.id 
                   ORDER BY pr.recorded_date DESC, pr.id DESC 
                   LIMIT 1
               ) as latest_price
        FROM materials m
        WHERE m.is_active = 1
        ORDER BY m.category, m.name;
    """)
    materials = cursor.fetchall()

    cursor.execute("SELECT id, name FROM suppliers WHERE is_active = 1 ORDER BY name;")
    suppliers = cursor.fetchall()
    conn.close()

    return render_template('calculator/create.html', materials=materials, suppliers=suppliers, form_data={})

@calculator_bp.route('/<int:id>')
def view(id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM project_estimates WHERE id = ?;", (id,))
    estimate = cursor.fetchone()
    if not estimate:
        flash("Estimate not found.", "danger")
        conn.close()
        return redirect(url_for('calculator.index'))

    cursor.execute("""
        SELECT ei.*, m.name as material_name, m.category as material_category, m.specification as material_spec,
               s.name as supplier_name
        FROM estimate_items ei
        JOIN materials m ON ei.material_id = m.id
        LEFT JOIN suppliers s ON ei.supplier_id = s.id
        WHERE ei.estimate_id = ?
        ORDER BY ei.id ASC;
    """, (id,))
    items = cursor.fetchall()

    conn.close()
    return render_template('calculator/view.html', estimate=estimate, items=items)

@calculator_bp.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM project_estimates WHERE id = ?;", (id,))
    conn.commit()
    conn.close()
    flash("Estimate removed successfully.", 'info')
    return redirect(url_for('calculator.index'))

@calculator_bp.route('/api/material-quote/<int:material_id>')
def material_quote_api(material_id):
    """Fetch latest price and unit for dynamic addition to estimate form."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, category, unit, specification FROM materials WHERE id = ?;", (material_id,))
    mat = cursor.fetchone()

    if not mat:
        conn.close()
        return jsonify({'error': 'Material not found'}), 404

    # Latest quotation
    cursor.execute("""
        SELECT pr.price, pr.supplier_id, s.name as supplier_name, pr.recorded_date
        FROM price_records pr
        LEFT JOIN suppliers s ON pr.supplier_id = s.id
        WHERE pr.material_id = ?
        ORDER BY pr.recorded_date DESC, pr.id DESC
        LIMIT 1;
    """, (material_id,))
    latest = cursor.fetchone()

    conn.close()

    return jsonify({
        'id': mat['id'],
        'name': mat['name'],
        'unit': mat['unit'],
        'specification': mat['specification'],
        'latest_price': latest['price'] if latest else 0.0,
        'supplier_id': latest['supplier_id'] if latest else None,
        'supplier_name': latest['supplier_name'] if latest else 'N/A'
    })
