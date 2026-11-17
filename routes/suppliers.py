from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database import get_db

suppliers_bp = Blueprint('suppliers', __name__, url_prefix='/suppliers')

@suppliers_bp.route('/')
def index():
    search = request.args.get('search', '').strip()
    origin = request.args.get('origin', '').strip()
    conn = get_db()
    cursor = conn.cursor()

    query = """
        SELECT s.*, 
               COUNT(pr.id) as quote_count,
               COUNT(DISTINCT pr.material_id) as materials_supplied_count
        FROM suppliers s
        LEFT JOIN price_records pr ON s.id = pr.supplier_id
        WHERE s.is_active = 1
    """
    params = []

    if search:
        query += " AND (s.name LIKE ? OR s.location LIKE ? OR s.contact_person LIKE ? OR s.supplier_type LIKE ?)"
        wildcard = f"%{search}%"
        params.extend([wildcard, wildcard, wildcard, wildcard])

    if origin == 'real':
        query += " AND s.data_origin = 'real'"
    elif origin == 'sample':
        query += " AND s.data_origin = 'sample'"

    query += " GROUP BY s.id ORDER BY (s.data_origin = 'real') DESC, s.name ASC;"
    suppliers = cursor.execute(query, params).fetchall()
    conn.close()

    return render_template('suppliers/index.html', suppliers=suppliers, search=search, selected_origin=origin)

@suppliers_bp.route('/<int:id>')
def view(id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM suppliers WHERE id = ?;", (id,))
    supplier = cursor.fetchone()
    if not supplier:
        flash("Supplier not found.", "danger")
        conn.close()
        return redirect(url_for('suppliers.index'))

    # Quotations provided by this supplier
    cursor.execute("""
        SELECT pr.*, m.name as material_name, m.category as material_category, m.specification as material_spec
        FROM price_records pr
        JOIN materials m ON pr.material_id = m.id
        WHERE pr.supplier_id = ?
        ORDER BY pr.recorded_date DESC, pr.id DESC;
    """, (id,))
    quotations = cursor.fetchall()

    conn.close()
    return render_template('suppliers/view.html', supplier=supplier, quotations=quotations)

@suppliers_bp.route('/new', methods=['GET', 'POST'])
def new():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        contact_person = request.form.get('contact_person', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        location = request.form.get('location', '').strip()
        notes = request.form.get('notes', '').strip()

        if not name:
            flash("Supplier name is required.", "danger")
            return render_template('suppliers/form.html', action='New', supplier=request.form)

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO suppliers (name, contact_person, phone, email, location, notes)
            VALUES (?, ?, ?, ?, ?, ?);
        """, (name, contact_person, phone, email, location, notes))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()

        flash(f"Supplier '{name}' was successfully added.", 'success')
        return redirect(url_for('suppliers.view', id=new_id))

    return render_template('suppliers/form.html', action='New', supplier={})

@suppliers_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
def edit(id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM suppliers WHERE id = ?;", (id,))
    supplier = cursor.fetchone()
    if not supplier:
        flash("Supplier not found.", "danger")
        conn.close()
        return redirect(url_for('suppliers.index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        contact_person = request.form.get('contact_person', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        location = request.form.get('location', '').strip()
        notes = request.form.get('notes', '').strip()

        if not name:
            flash("Supplier name is required.", "danger")
            conn.close()
            return render_template('suppliers/form.html', action='Edit', supplier=request.form)

        cursor.execute("""
            UPDATE suppliers 
            SET name = ?, contact_person = ?, phone = ?, email = ?, location = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?;
        """, (name, contact_person, phone, email, location, notes, id))
        conn.commit()
        conn.close()

        flash(f"Supplier '{name}' was updated successfully.", 'success')
        return redirect(url_for('suppliers.view', id=id))

    conn.close()
    return render_template('suppliers/form.html', action='Edit', supplier=supplier)

@suppliers_bp.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM suppliers WHERE id = ?;", (id,))
    row = cursor.fetchone()
    if row:
        s_name = row['name']
        cursor.execute("DELETE FROM suppliers WHERE id = ?;", (id,))
        conn.commit()
        flash(f"Supplier '{s_name}' was removed.", 'info')
    conn.close()
    return redirect(url_for('suppliers.index'))
