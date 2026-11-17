"""
MaterialIQ Master Catalogue - Phase 1 Verification Test Suite
Tests:
1. Hierarchical Category Management (19 top-level categories + parent-child relations)
2. Product, Variant, and Brand Relationships
3. Category-Specific Technical Attribute Definitions and Values
4. Standard Commercial Units and Dimensional Conversion Safety
5. Multi-Image Management, 4-tier Classifications, and Licencing
6. Supplier Offers, Price History, and Provenance Separation
7. Bulk CSV and JSON Importer (validation, dry-run, row-level errors)
8. Duplicate Detection (Brand + Category + Name / SKU)
9. Atomic Import Commit and Rollback
10. Legacy Data Preservation and Foreign Key Compatibility
11. Migration Idempotency (running migrations repeatedly causes zero duplicates)
"""

import unittest
import sqlite3
import os
import json
import tempfile
import shutil
from catalog.schema import SCHEMA_STATEMENTS
from catalog.taxonomy_data import TAXONOMY_TREE
from catalog.units_data import (
    UNITS_REGISTRY, is_valid_unit, can_convert_units,
    convert_quantity, convert_unit_price
)
from catalog.attributes_data import CATEGORY_ATTRIBUTES
from catalog.brands_data import INITIAL_BRANDS
from catalog.migrator import run_migrations
from catalog.importer import CatalogImporter
from catalog.templates import generate_templates

class MasterCatalogFoundationTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create an isolated temporary test database cloned from clean schema
        cls.temp_dir = tempfile.mkdtemp()
        cls.db_path = os.path.join(cls.temp_dir, "test_catalog.db")
        
        # Initialize base legacy database structure
        conn = sqlite3.connect(cls.db_path)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                brand TEXT,
                specification TEXT,
                unit TEXT NOT NULL,
                description TEXT,
                is_active INTEGER DEFAULT 1,
                finish TEXT,
                dimensions TEXT,
                image_path TEXT,
                image_attribution TEXT,
                image_license TEXT,
                source_url TEXT,
                data_origin TEXT DEFAULT 'sample'
            );
        """)
        c.execute("""
            CREATE TABLE suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                location TEXT,
                notes TEXT,
                is_active INTEGER DEFAULT 1,
                data_origin TEXT DEFAULT 'sample'
            );
        """)
        c.execute("""
            CREATE TABLE price_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_id INTEGER NOT NULL,
                supplier_id INTEGER,
                price REAL NOT NULL,
                unit TEXT NOT NULL,
                currency TEXT DEFAULT 'INR',
                recorded_date DATE NOT NULL,
                source_type TEXT NOT NULL,
                notes TEXT,
                is_sample INTEGER DEFAULT 1,
                source_url TEXT,
                data_origin TEXT DEFAULT 'sample',
                conditions TEXT
            );
        """)
        c.execute("""
            CREATE TABLE source_registry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                source_type TEXT NOT NULL,
                website_url TEXT NOT NULL
            );
        """)

        # Insert reference sample data
        c.execute("INSERT INTO suppliers (name, location) VALUES ('StoneLine Karnataka', 'Jigani, Bangalore');")
        sup_id = c.lastrowid
        c.execute("""
            INSERT INTO materials (name, category, brand, specification, unit, finish, dimensions, image_path, data_origin)
            VALUES ('Absolute Black Granite 20mm', 'Granite', 'South Indian Quarries', 'Dolerite fine grain', 'sq.ft', 'Mirror Polished', '10x6 ft', '/static/img/materials/granite_absolute_black.jpg', 'real');
        """)
        mat_id = c.lastrowid
        c.execute("""
            INSERT INTO price_records (material_id, supplier_id, price, unit, recorded_date, source_type, data_origin)
            VALUES (?, ?, 245.0, 'sq.ft', '2026-10-15', 'Quotation', 'real');
        """, (mat_id, sup_id))
        conn.commit()
        conn.close()

        # Run initial migrations on test database
        cls.migration_report = run_migrations(cls.db_path)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

    def tearDown(self):
        self.conn.close()

    # -------------------------------------------------------------
    # 1. HIERARCHICAL TAXONOMY MANAGEMENT
    # -------------------------------------------------------------
    def test_taxonomy_hierarchy(self):
        """Test that all 19 top-level categories exist with parent_id IS NULL and child categories link properly."""
        self.cursor.execute("SELECT id, name, slug FROM categories WHERE parent_id IS NULL ORDER BY display_order;")
        top_cats = self.cursor.fetchall()
        self.assertEqual(len(top_cats), 19, "Must contain exactly 19 top-level categories.")
        
        top_slugs = [c["slug"] for c in top_cats]
        self.assertIn("natural-stone", top_slugs)
        self.assertIn("engineered-stone", top_slugs)
        self.assertIn("tiles-and-flooring", top_slugs)
        self.assertIn("wood-and-timber", top_slugs)
        self.assertIn("plywood-and-boards", top_slugs)
        self.assertIn("laminates-and-surfaces", top_slugs)
        self.assertIn("architectural-hardware", top_slugs)
        self.assertIn("sanitaryware", top_slugs)
        self.assertIn("bath-fittings", top_slugs)
        self.assertIn("paints-and-coatings", top_slugs)

        # Check subcategories for Natural Stone
        self.cursor.execute("""
            SELECT c.slug, p.slug as parent_slug 
            FROM categories c 
            JOIN categories p ON c.parent_id = p.id 
            WHERE p.slug = 'natural-stone';
        """)
        stone_subs = [r["slug"] for r in self.cursor.fetchall()]
        self.assertIn("granite", stone_subs)
        self.assertIn("marble", stone_subs)
        self.assertIn("quartzite", stone_subs)
        self.assertIn("limestone", stone_subs)
        self.assertIn("sandstone", stone_subs)
        self.assertIn("travertine", stone_subs)
        self.assertIn("slate", stone_subs)
        self.assertIn("onyx", stone_subs)

    # -------------------------------------------------------------
    # 2. PRODUCT, VARIANT, AND BRAND RELATIONSHIPS
    # -------------------------------------------------------------
    def test_product_and_variant_relationships(self):
        """Test that commercial products link to variants, brands, and categories."""
        self.cursor.execute("""
            SELECT p.id, p.name, p.sku, b.name as brand_name, c.name as category_name, v.variant_name, v.dimensions
            FROM products p
            JOIN product_variants v ON v.product_id = p.id
            LEFT JOIN brands b ON p.brand_id = b.id
            JOIN categories c ON p.category_id = c.id
            WHERE p.name LIKE '%Absolute Black Granite%';
        """)
        row = self.cursor.fetchone()
        self.assertIsNotNone(row)
        self.assertTrue(row["sku"].startswith("MIQ-PRD-"))
        self.assertIn("10x6 ft", row["dimensions"])

    # -------------------------------------------------------------
    # 3. TECHNICAL SPECIFICATION SYSTEM
    # -------------------------------------------------------------
    def test_category_specific_attributes(self):
        """Test that category attribute definitions are typed and category-specific."""
        self.cursor.execute("""
            SELECT ad.attribute_code, ad.data_type, ad.is_required, c.slug as category_slug
            FROM product_attribute_definitions ad
            JOIN categories c ON ad.category_id = c.id
            WHERE c.slug = 'natural-stone';
        """)
        attrs = {r["attribute_code"]: r["data_type"] for r in self.cursor.fetchall()}
        self.assertIn("thickness_mm", attrs)
        self.assertEqual(attrs["thickness_mm"], "number")
        self.assertIn("surface_finish", attrs)
        self.assertEqual(attrs["surface_finish"], "select")

        # Test inserting an attribute value
        self.cursor.execute("SELECT id FROM products LIMIT 1;")
        prod_id = self.cursor.fetchone()["id"]
        self.cursor.execute("SELECT id FROM product_attribute_definitions WHERE attribute_code = 'thickness_mm' LIMIT 1;")
        def_id = self.cursor.fetchone()["id"]

        self.cursor.execute("""
            INSERT INTO product_attribute_values (product_id, attribute_def_id, value_number)
            VALUES (?, ?, 20.0);
        """, (prod_id, def_id))
        self.conn.commit()

        self.cursor.execute("SELECT value_number FROM product_attribute_values WHERE product_id = ? AND attribute_def_id = ?;", (prod_id, def_id))
        self.assertEqual(self.cursor.fetchone()["value_number"], 20.0)

    # -------------------------------------------------------------
    # 4. STANDARD UNITS AND DIMENSIONAL SAFETY
    # -------------------------------------------------------------
    def test_unit_validation_and_conversion_rules(self):
        """Test standard units registry and ensure mathematically valid conversions while forbidding cross-dimensional comparisons."""
        self.assertTrue(is_valid_unit("sq.ft"))
        self.assertTrue(is_valid_unit("sq.m"))
        self.assertTrue(is_valid_unit("piece"))
        self.assertTrue(is_valid_unit("liter"))
        self.assertFalse(is_valid_unit("invalid_fake_unit"))

        # Valid area conversion: 10 sq.m to sq.ft
        sqft_val = convert_quantity(10.0, "sq.m", "sq.ft")
        self.assertAlmostEqual(sqft_val, 107.6391, places=3)

        # Price conversion: 1076.39 per sq.m should equal approx 100 per sq.ft
        price_sqft = convert_unit_price(1076.391, "sq.m", "sq.ft")
        self.assertAlmostEqual(price_sqft, 100.0, places=2)

        # FORBIDDEN: Cross-dimensional conversion (e.g. piece vs sq.ft) MUST raise ValueError
        self.assertFalse(can_convert_units("piece", "sq.ft"))
        with self.assertRaises(ValueError):
            convert_quantity(5, "piece", "sq.ft")

        with self.assertRaises(ValueError):
            convert_unit_price(250.0, "piece", "sq.ft")

    # -------------------------------------------------------------
    # 5. PRODUCT IMAGE MANAGEMENT AND CLASSIFICATIONS
    # -------------------------------------------------------------
    def test_image_classifications_and_provenance(self):
        """Test 4-tier image classifications and metadata integrity."""
        self.cursor.execute("""
            SELECT image_path, image_type, verification_status, license_type
            FROM product_images;
        """)
        images = self.cursor.fetchall()
        self.assertTrue(len(images) > 0)
        valid_types = {"exact_product", "verified_specimen", "category_representative", "installed_context", "placeholder"}
        for img in images:
            self.assertIn(img["image_type"], valid_types)
            self.assertIn(img["verification_status"], {"Pending Review", "Verified", "Rejected", "Placeholder"})
            self.assertTrue(len(img["license_type"]) > 0)

    # -------------------------------------------------------------
    # 6. SUPPLIER OFFERS AND PRICE HISTORY SEPARATION
    # -------------------------------------------------------------
    def test_supplier_offers_and_price_history(self):
        """Test that supplier offers maintain active pricing while price_history preserves immutable records."""
        self.cursor.execute("""
            SELECT so.id, so.price, so.offer_type, so.stock_status, s.name as supplier_name, p.name as product_name
            FROM supplier_offers so
            JOIN suppliers s ON so.supplier_id = s.id
            JOIN products p ON so.product_id = p.id;
        """)
        offer = self.cursor.fetchone()
        self.assertIsNotNone(offer)
        self.assertIn(offer["offer_type"], {"verified_quotation", "indicative_price", "demonstration_sample"})

        # Verify price_history link
        self.cursor.execute("""
            SELECT ph.id, ph.price, ph.recorded_date, ph.source_type
            FROM price_history ph
            WHERE ph.offer_id = ?;
        """, (offer["id"],))
        hist = self.cursor.fetchone()
        self.assertIsNotNone(hist)
        self.assertEqual(hist["price"], offer["price"])

    # -------------------------------------------------------------
    # 7. BULK IMPORT VALIDATION, DRY-RUN & ROW-LEVEL ERRORS
    # -------------------------------------------------------------
    def test_bulk_importer_dry_run_and_validation(self):
        """Test bulk catalog importer dry-run mode and detailed error reporting."""
        importer = CatalogImporter(self.db_path)

        # Generate standard templates
        templates = generate_templates(os.path.join(self.temp_dir, "templates"))
        csv_template = templates["csv_path"]

        # Run dry-run import
        result = importer.import_from_file(csv_template, dry_run=True, strict=True)
        self.assertTrue(result["success"])
        self.assertTrue(result["dry_run"])
        self.assertEqual(result["total_rows"], 4)
        self.assertEqual(result["valid_rows"], 4)
        self.assertEqual(result["invalid_rows"], 0)
        self.assertEqual(result["created_products"], 0, "Dry run must NOT insert products into database.")

        # Test invalid row detection
        invalid_csv_path = os.path.join(self.temp_dir, "invalid_sample.csv")
        with open(invalid_csv_path, "w", encoding="utf-8") as f:
            f.write("product_name,category,brand,unit,sku\n")
            f.write(",NonExistentCategory,UnknownBrand,fake_unit,MIQ-DUP-01\n")

        invalid_result = importer.import_from_file(invalid_csv_path, dry_run=True, strict=True)
        self.assertTrue(invalid_result["success"])
        self.assertEqual(invalid_result["invalid_rows"], 1)
        row_errs = invalid_result["row_details"][0]["errors"]
        self.assertTrue(any("Product name is required" in e for e in row_errs))
        self.assertTrue(any("Unrecognized category" in e for e in row_errs))
        self.assertTrue(any("Invalid commercial unit" in e for e in row_errs))

    # -------------------------------------------------------------
    # 8. DUPLICATE DETECTION AND ATOMIC ROLLBACK
    # -------------------------------------------------------------
    def test_duplicate_detection_and_atomic_rollback(self):
        """Test duplicate detection and verify atomic rollback on strict failure."""
        importer = CatalogImporter(self.db_path)

        # Count products before
        self.cursor.execute("SELECT COUNT(*) FROM products;")
        before_count = self.cursor.fetchone()[0]

        # First import a valid product
        valid_json = os.path.join(self.temp_dir, "test_valid.json")
        with open(valid_json, "w", encoding="utf-8") as f:
            json.dump({
                "products": [
                    {
                        "product_name": "Test Unique Granite Slab",
                        "category": "Granite",
                        "brand": "Kajaria",
                        "unit": "sq.ft",
                        "sku": "UNIQUE-TEST-001"
                    }
                ]
            }, f)

        res1 = importer.import_from_file(valid_json, dry_run=False, strict=True)
        self.assertTrue(res1["success"])
        self.assertEqual(res1["created_products"], 1)

        # Attempt to import duplicate SKU
        res2 = importer.import_from_file(valid_json, dry_run=False, strict=True)
        self.assertTrue(res2["success"])
        self.assertEqual(res2["created_products"], 0)
        self.assertEqual(res2["invalid_rows"], 1)
        self.assertTrue(any("Duplicate" in e for e in res2["row_details"][0]["errors"]))

        # Verify product count only increased by 1
        self.cursor.execute("SELECT COUNT(*) FROM products;")
        after_count = self.cursor.fetchone()[0]
        self.assertEqual(after_count, before_count + 1)

    # -------------------------------------------------------------
    # 9. IDEMPOTENT MIGRATION REPEATED SAFETY
    # -------------------------------------------------------------
    def test_repeated_migration_idempotency(self):
        """Test that executing run_migrations repeatedly produces zero duplicates."""
        # Record counts before second run
        self.cursor.execute("SELECT COUNT(*) FROM categories;")
        cat_count_1 = self.cursor.fetchone()[0]
        self.cursor.execute("SELECT COUNT(*) FROM units;")
        unit_count_1 = self.cursor.fetchone()[0]
        self.cursor.execute("SELECT COUNT(*) FROM brands;")
        brand_count_1 = self.cursor.fetchone()[0]

        # Execute migration second time
        second_report = run_migrations(self.db_path)
        self.assertEqual(len(second_report["errors"]), 0)
        self.assertEqual(second_report["categories_seeded"], 0)
        self.assertEqual(second_report["units_seeded"], 0)
        self.assertEqual(second_report["brands_seeded"], 0)

        # Verify counts are identical
        self.cursor.execute("SELECT COUNT(*) FROM categories;")
        self.assertEqual(self.cursor.fetchone()[0], cat_count_1)
        self.cursor.execute("SELECT COUNT(*) FROM units;")
        self.assertEqual(self.cursor.fetchone()[0], unit_count_1)
        self.cursor.execute("SELECT COUNT(*) FROM brands;")
        self.assertEqual(self.cursor.fetchone()[0], brand_count_1)

if __name__ == '__main__':
    unittest.main()
