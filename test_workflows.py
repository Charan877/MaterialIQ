"""Isolated End-to-End Business Workflows Smoke Test for MaterialIQ."""
import unittest
from app import create_app
from database import get_db


class BusinessWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_complete_business_workflows(self):
        # -------------------------------------------------------------
        # WORKFLOW A: Material CRUD Workflow
        # -------------------------------------------------------------
        # 1. Add Material
        res_mat = self.client.post('/materials/new', data={
            'name': 'Smoke Test Onyx Slab 18mm',
            'category': 'Marble',
            'brand': 'Marva Imports',
            'specification': 'Translucent honey onyx',
            'unit': 'sq.ft',
            'finish': 'Mirror Polished',
            'dimensions': '8x4 ft',
            'description': 'Feature wall stone'
        }, follow_redirects=True)
        self.assertEqual(res_mat.status_code, 200)
        self.assertIn(b'Smoke Test Onyx Slab', res_mat.data)

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT id FROM materials WHERE name = 'Smoke Test Onyx Slab 18mm'")
        mat_row = c.fetchone()
        self.assertIsNotNone(mat_row)
        test_mat_id = mat_row['id']
        conn.close()

        # 2. Edit Material
        res_edit = self.client.post(f'/materials/{test_mat_id}/edit', data={
            'name': 'Smoke Test Onyx Slab 20mm',
            'category': 'Marble',
            'brand': 'Marva Imports',
            'specification': 'Translucent honey onyx 20mm',
            'unit': 'sq.ft',
            'finish': 'Honed',
            'dimensions': '9x5 ft',
            'description': 'Updated description'
        }, follow_redirects=True)
        self.assertEqual(res_edit.status_code, 200)
        self.assertIn(b'Smoke Test Onyx Slab 20mm', res_edit.data)

        # 3. View Material
        res_view = self.client.get(f'/materials/{test_mat_id}')
        self.assertEqual(res_view.status_code, 200)
        self.assertIn(b'Translucent honey onyx 20mm', res_view.data)

        # -------------------------------------------------------------
        # WORKFLOW B: Supplier CRUD Workflow
        # -------------------------------------------------------------
        # 1. Add Supplier
        res_sup = self.client.post('/suppliers/new', data={
            'name': 'Smoke Test Stone Quarry',
            'contact_person': 'Anil Rao',
            'phone': '+91 91234 56789',
            'email': 'quarry@smoketest.in',
            'location': 'Kishangarh, Rajasthan',
            'notes': 'Direct quarry supplier'
        }, follow_redirects=True)
        self.assertEqual(res_sup.status_code, 200)
        self.assertIn(b'Smoke Test Stone Quarry', res_sup.data)

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT id FROM suppliers WHERE name = 'Smoke Test Stone Quarry'")
        sup_row = c.fetchone()
        self.assertIsNotNone(sup_row)
        test_sup_id = sup_row['id']
        conn.close()

        # 2. Edit Supplier
        res_sup_edit = self.client.post(f'/suppliers/{test_sup_id}/edit', data={
            'name': 'Smoke Test Stone Quarry Ltd',
            'contact_person': 'Anil Rao',
            'phone': '+91 91234 56789',
            'email': 'quarry@smoketest.in',
            'location': 'Kishangarh, Rajasthan',
            'notes': 'Direct quarry supplier updated'
        }, follow_redirects=True)
        self.assertEqual(res_sup_edit.status_code, 200)
        self.assertIn(b'Smoke Test Stone Quarry Ltd', res_sup_edit.data)

        # 3. View Supplier
        res_sup_view = self.client.get(f'/suppliers/{test_sup_id}')
        self.assertEqual(res_sup_view.status_code, 200)
        self.assertIn(b'Direct quarry supplier updated', res_sup_view.data)

        # -------------------------------------------------------------
        # WORKFLOW C: Quotation Workflow & Price Preservation
        # -------------------------------------------------------------
        conn = get_db()
        c = conn.cursor()
        c.execute('SELECT count(*) FROM price_records WHERE material_id = 1')
        initial_quotes = c.fetchone()[0]
        conn.close()

        res_quote = self.client.post('/prices/new', data={
            'material_id': 1,
            'supplier_id': 1,
            'price': '104.25',
            'recorded_date': '2026-11-15',
            'source_type': 'Quotation',
            'notes': 'Smoke test quotation',
            'is_sample': 0
        }, follow_redirects=True)
        self.assertEqual(res_quote.status_code, 200)
        self.assertIn(b'104.25', res_quote.data)

        conn = get_db()
        c = conn.cursor()
        c.execute('SELECT count(*) FROM price_records WHERE material_id = 1')
        new_quotes = c.fetchone()[0]
        self.assertEqual(new_quotes, initial_quotes + 1, 'Price history was not preserved!')

        c.execute("SELECT id FROM price_records WHERE notes = 'Smoke test quotation'")
        test_quote_id = c.fetchone()['id']
        conn.close()

        # -------------------------------------------------------------
        # WORKFLOW D: Project Cost Calculator & Printable BOQ
        # -------------------------------------------------------------
        res_calc = self.client.post('/calculator/new', data={
            'project_name': 'Smoke Test Villa Project',
            'client_name': 'Dr. Ramanathan',
            'location': 'Sadashivanagar, Bangalore',
            'status': 'Draft',
            'notes': 'Testing full BOQ calculation',
            'material_id[]': ['1', '2'],
            'supplier_id[]': ['1', '1'],
            'quantity[]': ['50', '20'],
            'unit_price[]': ['100.00', '150.00'],
            'item_notes[]': ['Living room paneling', 'Kitchen cabinets']
        }, follow_redirects=True)
        # Expected total: 50*100 + 20*150 = 5000 + 3000 = 8000.00
        self.assertEqual(res_calc.status_code, 200)
        self.assertIn(b'Smoke Test Villa Project', res_calc.data)
        self.assertIn(b'8,000.00', res_calc.data)

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT id FROM project_estimates WHERE project_name = 'Smoke Test Villa Project'")
        test_est_id = c.fetchone()['id']
        conn.close()

        res_boq = self.client.get(f'/calculator/{test_est_id}')
        self.assertEqual(res_boq.status_code, 200)
        self.assertIn(b'8,000.00', res_boq.data)
        self.assertIn(b'Standard Scope Exclusions', res_boq.data)
        self.assertIn(b'Marva Granites & Marbles', res_boq.data)

        # -------------------------------------------------------------
        # WORKFLOW E: Forecasting Workflow
        # -------------------------------------------------------------
        res_fc = self.client.get('/forecasting/?material_id=1&supplier_id=1&horizon=15&model=best')
        self.assertEqual(res_fc.status_code, 200)
        self.assertIn(b'15-Day Projected Price', res_fc.data)
        self.assertIn(b'DATA FRESHNESS:', res_fc.data)
        self.assertIn(b'forecastChart', res_fc.data)
        self.assertIn(b'Linear Regression', res_fc.data)

        # -------------------------------------------------------------
        # CLEANUP
        # -------------------------------------------------------------
        self.client.post(f'/calculator/{test_est_id}/delete')
        
        conn = get_db()
        c = conn.cursor()
        c.execute('DELETE FROM price_records WHERE id = ?', (test_quote_id,))
        conn.commit()
        conn.close()

        self.client.post(f'/materials/{test_mat_id}/delete')
        self.client.post(f'/suppliers/{test_sup_id}/delete')


if __name__ == '__main__':
    unittest.main()
