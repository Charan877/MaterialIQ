import unittest
from app import create_app
from database import get_db, init_db
from seed_data import seed_database
import json

class MaterialIQTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_dashboard_renders(self):
        """Test dashboard page loads with status 200 and key metrics."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Interior Procurement Dashboard', response.data)
        self.assertIn(b'Materials Tracked', response.data)
        self.assertIn(b'Historical Quotations', response.data)

    def test_dashboard_trend_api(self):
        """Test dashboard trend API returns valid JSON datasets."""
        response = self.client.get('/api/dashboard/trend')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('datasets', data)
        self.assertTrue(len(data['datasets']) > 0)

    def test_materials_catalog(self):
        """Test materials catalog listing and material details."""
        response = self.client.get('/materials/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Commercial Plywood', response.data)

        # View single material (id=1)
        response_view = self.client.get('/materials/1')
        self.assertEqual(response_view.status_code, 200)
        self.assertIn(b'Historical Quotation Records', response_view.data)

    def test_material_creation(self):
        """Test adding a new interior material."""
        payload = {
            'name': 'Test Teak Wood Veneer 4mm',
            'category': 'Other Interior Materials',
            'brand': 'Natural Woods',
            'specification': 'Quarter cut teak veneer, 8x4 ft sheet',
            'unit': 'sheet',
            'description': 'Feature wall accent'
        }
        response = self.client.post('/materials/new', data=payload, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Teak Wood Veneer 4mm', response.data)

    def test_supplier_catalog_and_creation(self):
        """Test supplier listing and creating a new supplier."""
        response = self.client.get('/suppliers/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'TimberCraft Materials', response.data)

        new_sup = {
            'name': 'DecoGlass & Mirrors Ltd',
            'contact_person': 'Ramesh Kumar',
            'phone': '+91 99887 76655',
            'email': 'contact@decoglass.in',
            'location': 'Koramangala, Bangalore',
            'notes': 'Wholesale glass and bronze mirrors dealer'
        }
        response_create = self.client.post('/suppliers/new', data=new_sup, follow_redirects=True)
        self.assertEqual(response_create.status_code, 200)
        self.assertIn(b'DecoGlass', response_create.data)

    def test_price_tracking_and_preservation(self):
        """Test recording quotations and preserving historical records."""
        response = self.client.get('/prices/')
        self.assertEqual(response.status_code, 200)

        # Add a new quotation for Commercial Plywood (id=1)
        new_quote = {
            'material_id': 1,
            'supplier_id': 1,
            'price': '102.50',
            'recorded_date': '2026-10-14',
            'source_type': 'Quotation',
            'notes': 'Test verified price quotation record',
            'is_sample': 0
        }
        post_resp = self.client.post('/prices/new', data=new_quote, follow_redirects=True)
        self.assertEqual(post_resp.status_code, 200)
        self.assertIn(b'102.50', post_resp.data)

    def test_price_analytics_and_pandas_calculation(self):
        """Test analytics page, change calculation, and chart API."""
        response = self.client.get('/analytics/?material_id=1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Historical Price Analytics', response.data)
        self.assertIn(b'Supplier Quotations Comparison Matrix', response.data)

        # Test chart API endpoint
        api_resp = self.client.get('/analytics/api/chart-data?material_id=1')
        self.assertEqual(api_resp.status_code, 200)
        api_data = json.loads(api_resp.data)
        self.assertIn('labels', api_data)
        self.assertIn('prices', api_data)
        self.assertTrue(len(api_data['labels']) > 0)

    def test_project_cost_calculator(self):
        """Test project estimate builder, dynamic line items, and calculation validation."""
        response = self.client.get('/calculator/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Interior Project Cost Calculator', response.data)

        # Create a new estimate with multiple materials
        estimate_payload = {
            'project_name': 'Greenwood Penthouse - Master Suite',
            'client_name': 'Kavita Nair',
            'location': 'Indiranagar, Bangalore',
            'status': 'Approved',
            'notes': 'Custom wardrobes and vanity joinery',
            'material_id[]': ['1', '2'],
            'supplier_id[]': ['1', '1'],
            'quantity[]': ['100', '50'],
            'unit_price[]': ['98.00', '139.00'],
            'item_notes[]': ['Wardrobe shutters', 'Bathroom vanity']
        }
        # Expected total: 100 * 98 + 50 * 139 = 9800 + 6950 = 16,750.00
        post_resp = self.client.post('/calculator/new', data=estimate_payload, follow_redirects=True)
        self.assertEqual(post_resp.status_code, 200)
        self.assertIn(b'Greenwood Penthouse', post_resp.data)
        self.assertIn(b'16,750.00', post_resp.data)
        # Exclusions notice check
        self.assertIn(b'Standard Scope Exclusions', post_resp.data)

    def test_forecasting_roadmap_and_about(self):
        """Test Stage 3 ML roadmap and architecture documentation pages."""
        forecasting_resp = self.client.get('/forecasting/')
        self.assertEqual(forecasting_resp.status_code, 200)
        self.assertIn(b'Machine-Learning Price Forecasting', forecasting_resp.data)
        self.assertIn(b'Dataset Readiness Assessment', forecasting_resp.data)

        about_resp = self.client.get('/about')
        self.assertEqual(about_resp.status_code, 200)
        self.assertIn(b'MySQL Database Migration Architecture', about_resp.data)

    def test_ml_forecasting_dashboard_and_api(self):
        """Test Stage 2 ML forecasting dashboard, horizons, and API."""
        # 1. Default load (material 1, 30 days)
        resp = self.client.get('/forecasting/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'30-Day Projected Price', resp.data)
        self.assertIn(b'Sample Data Forecast', resp.data)
        self.assertIn(b'forecastChart', resp.data)

        # 2. Material selection and 7-day horizon
        resp_7d = self.client.get('/forecasting/?material_id=1&horizon=7')
        self.assertEqual(resp_7d.status_code, 200)
        self.assertIn(b'7-Day Projected Price', resp_7d.data)

        # 3. 15-day horizon and supplier selection
        resp_sup = self.client.get('/forecasting/?material_id=1&supplier_id=1&horizon=15')
        self.assertEqual(resp_sup.status_code, 200)
        self.assertIn(b'15-Day Projected Price', resp_sup.data)

        # 4. Verified-only mode enforcement with insufficient verified data
        resp_verified = self.client.get('/forecasting/?material_id=1&data_mode=verified_only')
        self.assertEqual(resp_verified.status_code, 200)
        self.assertIn(b'Insufficient Verified Market Observations', resp_verified.data)

        # 5. Material with insufficient historical quotes (< 3)
        resp_no_data = self.client.get('/forecasting/?material_id=22')
        self.assertEqual(resp_no_data.status_code, 200)
        self.assertIn(b'Insufficient Historical Data', resp_no_data.data)

        # 6. JSON API endpoint
        api_resp = self.client.get('/forecasting/api/forecast?material_id=1&horizon=15')
        self.assertEqual(api_resp.status_code, 200)
        api_data = json.loads(api_resp.data)
        self.assertEqual(api_data['status'], 'ok')
        self.assertIn('forecasts', api_data)
        self.assertIn('evaluation', api_data)
        self.assertIn('freshness', api_data)
        self.assertIn('forecast_dates', api_data)

    def test_forecast_freshness_and_origin_audit(self):
        """Test Stage 2.1 freshness audit indicators, stale warning, and forecast date integrity."""
        # Material 1 has last quotation in Oct 2026, which is > 30 days old relative to current date Nov 2026
        resp = self.client.get('/forecasting/?material_id=1')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'DATA FRESHNESS:', resp.data)
        self.assertIn(b'STALE', resp.data)
        self.assertIn(b'Observation Gap:', resp.data)
        self.assertIn(b'Projection Window', resp.data)
        self.assertIn(b'Projection Type: Historical-Origin', resp.data)

        # Verify JSON API also surfaces freshness and forecast_dates
        api_resp = self.client.get('/forecasting/api/forecast?material_id=1&horizon=30')
        self.assertEqual(api_resp.status_code, 200)
        data = json.loads(api_resp.data)
        self.assertIn('freshness', data)
        self.assertEqual(data['freshness']['status'], 'STALE')
        self.assertEqual(data['forecast_dates']['projection_type'], 'historical_origin')
        self.assertTrue(data['forecast_dates']['latest_historical_date'].startswith('2026-10-'))
        self.assertTrue(data['forecast_dates']['forecast_start_date'].startswith('2026-10-'))

    def test_business_profile_and_gstin_validation(self):
        """Test business profile viewing, editing, and GSTIN format validation."""
        response = self.client.get('/profile')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Marva Granites & Marbles', response.data)
        self.assertIn(b'Business Profile', response.data)

        edit_page = self.client.get('/profile/edit')
        self.assertEqual(edit_page.status_code, 200)

        # 1. Invalid GSTIN format rejection test
        invalid_payload = {
            'name': 'Marva Granites & Marbles',
            'tagline': 'Intelligent Price Forecasting for Interior Businesses',
            'gstin': 'INVALID-GSTIN-123',
            'address': 'Bannerghatta Main Road, Bangalore, Karnataka 560076',
            'phone': '+91 98450 12345',
            'email': 'procurement@marvastones.com',
            'website': 'https://www.marvastones.com',
            'categories': 'Granite, Marble, and Interior Materials'
        }
        resp_invalid = self.client.post('/profile/edit', data=invalid_payload, follow_redirects=True)
        self.assertEqual(resp_invalid.status_code, 200)
        self.assertIn(b'Invalid GSTIN format', resp_invalid.data)

        # 2. Valid GSTIN format acceptance test (Standard 15-char Indian GSTIN)
        valid_gstin = '29ABCDE1234F1Z5'
        valid_payload = {
            'name': 'Marva Granites & Marbles',
            'tagline': 'Intelligent Price Forecasting for Interior Businesses',
            'gstin': valid_gstin,
            'address': 'Bannerghatta Main Road, Bangalore, Karnataka 560076',
            'phone': '+91 98450 12345',
            'email': 'procurement@marvastones.com',
            'website': 'https://www.marvastones.com',
            'categories': 'Granite, Marble, and Interior Materials'
        }
        resp_valid = self.client.post('/profile/edit', data=valid_payload, follow_redirects=True)
        self.assertEqual(resp_valid.status_code, 200)
        self.assertIn(b'Business profile updated successfully', resp_valid.data)
        self.assertIn(valid_gstin.encode(), resp_valid.data)

        # 3. Verify GSTIN appears on project estimate sheet
        calc_resp = self.client.get('/calculator/1')
        self.assertEqual(calc_resp.status_code, 200)
        self.assertIn(valid_gstin.encode(), calc_resp.data)
        self.assertIn(b'Marva Granites & Marbles', calc_resp.data)

    def test_granite_marble_catalog(self):
        """Test Granite and Marble categories, finish, dimensions, and creation."""
        # Granite listing
        granite_resp = self.client.get('/materials/?category=Granite')
        self.assertEqual(granite_resp.status_code, 200)
        self.assertIn(b'Black Galaxy Granite', granite_resp.data)

        # Marble listing
        marble_resp = self.client.get('/materials/?category=Marble')
        self.assertEqual(marble_resp.status_code, 200)
        self.assertIn(b'Makrana Pure White Marble', marble_resp.data)

        # Add new Granite stone material with finish and dimensions
        new_stone = {
            'name': 'Imperial Red Granite 18mm',
            'category': 'Granite',
            'brand': 'Deccan Natural Stones',
            'specification': 'High density Jhansi red granite slab',
            'finish': 'Mirror Polished',
            'dimensions': '8ft x 4ft (18mm thickness)',
            'unit': 'sq.ft',
            'description': 'Premium kitchen countertop and elevator cladding stone'
        }
        resp = self.client.post('/materials/new', data=new_stone, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Imperial Red Granite 18mm', resp.data)

if __name__ == '__main__':
    unittest.main()
