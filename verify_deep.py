import sqlite3
import json
import urllib.request
import urllib.parse
from app import create_app
from database import get_db, init_db
from seed_data import seed_database
import pandas as pd

def run_deep_verification():
    print("==================================================")
    print("STARTING DEEP VERIFICATION OF MATERIALIQ STAGE 1")
    print("==================================================")

    # 1. Reset database to clean baseline for consistent verification
    seed_database(force=True)
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()

    results = {
        'routes': {},
        'crud': {},
        'price_preservation': {},
        'analytics_accuracy': {},
        'cost_calculator': {},
        'navigation_and_assets': {},
        'data_integrity': {}
    }

    # -----------------------------------------------------------------
    # STEP 3: Test Routes
    # -----------------------------------------------------------------
    print("\n--- 1. Testing Core HTTP Routes ---")
    routes_to_test = [
        ('/', 'Interior Procurement Dashboard'),
        ('/materials/', 'Materials Catalog'),
        ('/suppliers/', 'Suppliers Directory'),
        ('/prices/', 'Material Price Tracking'),
        ('/analytics/', 'Historical Price Analytics'),
        ('/calculator/', 'Interior Project Cost Calculator'),
        ('/forecasting/', 'Machine-Learning Price Forecasting'),
        ('/about', 'MaterialIQ Architecture & Documentation'),
        ('/profile', 'Business Profile')
    ]

    for route, expected_text in routes_to_test:
        resp = client.get(route)
        is_ok = resp.status_code == 200 and expected_text.encode('utf-8') in resp.data
        results['routes'][route] = {'status': resp.status_code, 'passed': is_ok}
        print(f"Route {route:16} -> Status {resp.status_code} | Match: {is_ok}")

    # -----------------------------------------------------------------
    # STEP 4: Material and Supplier CRUD Operations & Price Preservation
    # -----------------------------------------------------------------
    print("\n--- 2. Testing Material & Supplier CRUD Operations ---")
    
    # 4A. Material CRUD
    # CREATE
    mat_create_resp = client.post('/materials/new', data={
        'name': 'CRUD Test Teak Wood 4mm',
        'category': 'Plywood',
        'brand': 'CenturyPly',
        'specification': '4mm natural teak face',
        'unit': 'sq.ft',
        'description': 'Decorative joinery veneer'
    }, follow_redirects=False)
    assert mat_create_resp.status_code == 302, f"Expected redirect, got {mat_create_resp.status_code}"
    new_mat_url = mat_create_resp.headers['Location']
    new_mat_id = int(new_mat_url.rstrip('/').split('/')[-1])
    print(f"Material Created successfully with ID: {new_mat_id}")

    # READ
    mat_read_resp = client.get(f'/materials/{new_mat_id}')
    assert mat_read_resp.status_code == 200 and b'CRUD Test Teak Wood 4mm' in mat_read_resp.data
    print("Material Read (View) successfully verified.")

    # UPDATE
    mat_update_resp = client.post(f'/materials/{new_mat_id}/edit', data={
        'name': 'CRUD Test Teak Wood 4mm Updated',
        'category': 'Plywood',
        'brand': 'CenturyPly Royal',
        'specification': '4mm natural teak face - Grade A',
        'unit': 'sq.ft',
        'description': 'Updated description'
    }, follow_redirects=True)
    assert mat_update_resp.status_code == 200 and b'CRUD Test Teak Wood 4mm Updated' in mat_update_resp.data
    print("Material Update successfully verified.")

    # DELETE
    mat_delete_resp = client.post(f'/materials/{new_mat_id}/delete', follow_redirects=True)
    assert mat_delete_resp.status_code == 200
    conn = get_db()
    c_check = conn.cursor()
    c_check.execute("SELECT * FROM materials WHERE id = ?;", (new_mat_id,))
    assert c_check.fetchone() is None, "Material was not deleted from database!"
    conn.close()
    print("Material Delete successfully verified in database.")
    results['crud']['materials'] = 'PASSED'

    # 4B. Supplier CRUD
    # CREATE
    sup_create_resp = client.post('/suppliers/new', data={
        'name': 'CRUD Test Vendor Depot',
        'contact_person': 'Ashok Sharma',
        'phone': '+91 99000 88776',
        'email': 'ashok@testdepot.com',
        'location': 'Yeshwanthpur, Bangalore',
        'notes': 'Wholesale plywood and hardware'
    }, follow_redirects=False)
    assert sup_create_resp.status_code == 302
    new_sup_url = sup_create_resp.headers['Location']
    new_sup_id = int(new_sup_url.rstrip('/').split('/')[-1])
    print(f"Supplier Created successfully with ID: {new_sup_id}")

    # READ
    sup_read_resp = client.get(f'/suppliers/{new_sup_id}')
    assert sup_read_resp.status_code == 200 and b'CRUD Test Vendor Depot' in sup_read_resp.data
    print("Supplier Read successfully verified.")

    # UPDATE
    sup_update_resp = client.post(f'/suppliers/{new_sup_id}/edit', data={
        'name': 'CRUD Test Vendor Depot Updated',
        'contact_person': 'Ashok Sharma',
        'phone': '+91 99000 88776',
        'email': 'ashok.updated@testdepot.com',
        'location': 'Yeshwanthpur Industrial Area',
        'notes': 'Updated credit terms'
    }, follow_redirects=True)
    assert sup_update_resp.status_code == 200 and b'CRUD Test Vendor Depot Updated' in sup_update_resp.data
    print("Supplier Update successfully verified.")

    # DELETE
    sup_delete_resp = client.post(f'/suppliers/{new_sup_id}/delete', follow_redirects=True)
    assert sup_delete_resp.status_code == 200
    conn = get_db()
    c_check = conn.cursor()
    c_check.execute("SELECT * FROM suppliers WHERE id = ?;", (new_sup_id,))
    assert c_check.fetchone() is None, "Supplier was not deleted from database!"
    conn.close()
    print("Supplier Delete successfully verified in database.")
    results['crud']['suppliers'] = 'PASSED'

    # 4C. Price Records Preservation
    print("\n--- 3. Testing Price Records Historical Preservation ---")
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM price_records WHERE material_id = 1;")
    initial_quotes_count = c.fetchone()[0]
    c.execute("SELECT price, recorded_date FROM price_records WHERE material_id = 1 ORDER BY recorded_date ASC;")
    initial_quotes = c.fetchall()
    conn.close()
    print(f"Initial quotations for Material 1: {initial_quotes_count} entries.")

    # Add a newer quotation
    client.post('/prices/new', data={
        'material_id': 1,
        'supplier_id': 1,
        'price': '105.00',
        'recorded_date': '2026-10-14',
        'source_type': 'Quotation',
        'notes': 'Verification new quotation preservation test',
        'is_sample': 0
    }, follow_redirects=True)

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM price_records WHERE material_id = 1;")
    after_quotes_count = c.fetchone()[0]
    assert after_quotes_count == initial_quotes_count + 1, "Price history was not preserved!"

    # Verify all older quotes still exist intact with exact same prices
    c.execute("SELECT price, recorded_date FROM price_records WHERE material_id = 1 AND recorded_date != '2026-10-14' ORDER BY recorded_date ASC;")
    preserved_quotes = c.fetchall()
    for q_init, q_pres in zip(initial_quotes, preserved_quotes):
        assert q_init['price'] == q_pres['price'] and q_init['recorded_date'] == q_pres['recorded_date']
    print(f"Verified: Historical prices preserved! Count went from {initial_quotes_count} to {after_quotes_count}.")
    results['price_preservation']['status'] = 'PASSED'

    # -----------------------------------------------------------------
    # STEP 5: Verify Price Analytics & Calculations Against Database
    # -----------------------------------------------------------------
    print("\n--- 4. Verifying Analytics Calculations Against Raw Database ---")
    # Query raw database for Material 1
    c.execute("""
        SELECT price, recorded_date, supplier_id 
        FROM price_records 
        WHERE material_id = 1 
        ORDER BY recorded_date ASC, id ASC;
    """)
    raw_records = c.fetchall()
    df_raw = pd.DataFrame([dict(r) for r in raw_records])
    
    expected_min = round(float(df_raw['price'].min()), 2)
    expected_max = round(float(df_raw['price'].max()), 2)
    expected_avg = round(float(df_raw['price'].mean()), 2)
    expected_latest = round(float(df_raw['price'].iloc[-1]), 2)
    expected_prev = round(float(df_raw['price'].iloc[-2]), 2)
    expected_diff = round(expected_latest - expected_prev, 2)
    expected_pct = round((expected_diff / expected_prev) * 100, 2)

    # Fetch Analytics view HTML
    analytics_resp = client.get('/analytics/?material_id=1')
    assert analytics_resp.status_code == 200
    analytics_html = analytics_resp.data.decode('utf-8')

    # Verify calculated numbers appear in HTML
    assert f"{expected_latest:,.2f}" in analytics_html, f"Latest price {expected_latest} not found in analytics HTML"
    assert f"{expected_diff:,.2f}" in analytics_html, f"Diff {expected_diff} not found in analytics HTML"
    assert f"{expected_pct:.2f}%" in analytics_html, f"Pct {expected_pct} not found in analytics HTML"
    assert f"{expected_min:,.2f}" in analytics_html, f"Min {expected_min} not found in analytics HTML"
    assert f"{expected_max:,.2f}" in analytics_html, f"Max {expected_max} not found in analytics HTML"
    assert f"{expected_avg:,.2f}" in analytics_html, f"Avg {expected_avg} not found in analytics HTML"

    print(f"Analytics Verification: Latest={expected_latest}, Diff={expected_diff}, Pct={expected_pct}%, Min={expected_min}, Max={expected_max}, Avg={expected_avg} - ALL MATCH EXACTLY!")

    # Verify Dashboard trend API data against database
    trend_resp = client.get('/api/dashboard/trend')
    assert trend_resp.status_code == 200
    trend_data = json.loads(trend_resp.data)
    assert 'datasets' in trend_data and len(trend_data['datasets']) == 3
    print("Dashboard trend API verified: returned top 3 materials time series.")
    results['analytics_accuracy']['status'] = 'PASSED'
    conn.close()

    # -----------------------------------------------------------------
    # STEP 6: Cost Calculator with Multiple Materials & Exact Math
    # -----------------------------------------------------------------
    print("\n--- 5. Testing Cost Calculator with Multiple Materials & Math ---")
    calc_payload = {
        'project_name': 'Multi-Material Comprehensive Estimate',
        'client_name': 'Aditi & Sanjay Rao',
        'location': 'Koramangala 4th Block, Bangalore',
        'status': 'Approved',
        'notes': 'Living, Dining and Kitchen cabinetry fitout',
        'material_id[]': ['1', '2', '6', '11'], # Ply MR, Ply BWP, Laminate Suede, Hinges
        'supplier_id[]': ['1', '1', '3', '2'],
        'quantity[]': ['250', '120', '15', '30'],
        'unit_price[]': ['98.00', '139.00', '1550.00', '215.00'],
        'item_notes[]': ['Living room console', 'Kitchen wet area carcass', 'Shutter laminates', 'Cabinet hinges']
    }
    # Expected:
    # 250 * 98.00 = 24,500.00
    # 120 * 139.00 = 16,680.00
    # 15 * 1550.00 = 23,250.00
    # 30 * 215.00 = 6,450.00
    # Total = 24500 + 16680 + 23250 + 6450 = 70,880.00
    expected_total = 70880.00

    calc_post_resp = client.post('/calculator/new', data=calc_payload, follow_redirects=False)
    assert calc_post_resp.status_code == 302
    est_url = calc_post_resp.headers['Location']
    est_id = int(est_url.rstrip('/').split('/')[-1])

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT total_cost FROM project_estimates WHERE id = ?;", (est_id,))
    db_total = c.fetchone()[0]
    assert abs(db_total - expected_total) < 0.01, f"DB total {db_total} != expected {expected_total}"

    c.execute("SELECT quantity, unit_price, total_price FROM estimate_items WHERE estimate_id = ?;", (est_id,))
    saved_items = c.fetchall()
    assert len(saved_items) == 4
    for it in saved_items:
        line_expected = round(it['quantity'] * it['unit_price'], 2)
        assert abs(it['total_price'] - line_expected) < 0.01, f"Line item mismatch: {it['total_price']} vs {line_expected}"

    conn.close()

    # Verify View page displays total and standard scope exclusions
    est_view_resp = client.get(f'/calculator/{est_id}')
    assert est_view_resp.status_code == 200
    est_view_html = est_view_resp.data.decode('utf-8')
    assert "70,880.00" in est_view_html
    assert "Standard Scope Exclusions" in est_view_html
    assert "Labour & Carpentry" in est_view_html
    assert "Handling & Transport" in est_view_html
    assert "Cutting Wastage" in est_view_html
    print(f"Cost Calculator Verified: 4 items, Total 70,880.00, Exclusions verified.")
    results['cost_calculator']['status'] = 'PASSED'

    # -----------------------------------------------------------------
    # STEP 7: Check Navigation Links & Static Assets
    # -----------------------------------------------------------------
    print("\n--- 6. Checking Navigation Links & Static Assets ---")
    # Verify static CSS is accessible
    css_resp = client.get('/static/css/style.css')
    assert css_resp.status_code == 200 and b'MaterialIQ' in css_resp.data
    print("Static Asset: /static/css/style.css -> 200 OK")

    # Verify base.html navigation links point to valid routes
    nav_links = [
        '/',
        '/materials/',
        '/suppliers/',
        '/prices/',
        '/analytics/',
        '/calculator/',
        '/forecasting/',
        '/about',
        '/profile'
    ]
    for link in nav_links:
        r = client.get(link)
        assert r.status_code == 200, f"Nav link {link} failed with {r.status_code}"
    print("All navigation sidebar links verified working.")
    results['navigation_and_assets']['status'] = 'PASSED'

    # -----------------------------------------------------------------
    # STEP 8: Sample Data Identification & Disclaimers
    # -----------------------------------------------------------------
    print("\n--- 7. Checking Data Ethics & Disclaimers ---")
    # Verify banner appears on dashboard
    dash_html = client.get('/').data.decode('utf-8')
    assert "Demonstration Dataset Active" in dash_html
    assert "simulated sample records" in dash_html

    # Verify sample vs verified badges on price tracking
    prices_html = client.get('/prices/').data.decode('utf-8')
    assert "badge-sample" in prices_html
    assert "Sample Data" in prices_html

    # Verify forecasting page explicitly states stage 3 roadmap without fake predictions
    forecasting_html = client.get('/forecasting/').data.decode('utf-8')
    assert "Stage 3 Planned Scope" in forecasting_html
    assert "Scheduled for Stage 3" in forecasting_html
    print("Data Integrity & Disclaimers Verified: No fake predictions; sample data clearly labeled.")
    results['data_integrity']['status'] = 'PASSED'

    # -----------------------------------------------------------------
    # STEP 9: Marva Granites & Marbles Business Profile & GSTIN Validation
    # -----------------------------------------------------------------
    print("\n--- 8. Checking Marva Granites & Marbles Business Profile & GSTIN Validation ---")
    prof_html = client.get('/profile').data.decode('utf-8')
    assert "Marva Granites & Marbles" in prof_html
    assert "Granite, Marble, and Interior Materials" in prof_html

    # Invalid GSTIN format rejection
    invalid_post = client.post('/profile/edit', data={
        'name': 'Marva Granites & Marbles',
        'gstin': 'INVALID-GST-FORMAT',
        'categories': 'Granite, Marble, and Interior Materials'
    }, follow_redirects=True)
    assert "Invalid GSTIN format" in invalid_post.data.decode('utf-8')

    # Valid GSTIN format acceptance
    valid_post = client.post('/profile/edit', data={
        'name': 'Marva Granites & Marbles',
        'gstin': '29ABCDE1234F1Z5',
        'categories': 'Granite, Marble, and Interior Materials'
    }, follow_redirects=True)
    assert "Business profile updated successfully" in valid_post.data.decode('utf-8')
    assert "29ABCDE1234F1Z5" in valid_post.data.decode('utf-8')

    # Verify GSTIN and letterhead appears on printable estimate
    est_sheet = client.get('/calculator/1').data.decode('utf-8')
    assert "Marva Granites & Marbles" in est_sheet
    assert "29ABCDE1234F1Z5" in est_sheet
    print("Business Profile, GSTIN Validation & Printable Estimate Verified.")

    # Reset back to clean demo data
    seed_database(force=True)

    print("\n==================================================")
    print("ALL DEEP VERIFICATION CHECKS COMPLETED SUCCESSFULLY!")
    print("==================================================")
    return results

if __name__ == '__main__':
    run_deep_verification()
