"""
MaterialIQ Phase 1 Audit & Legacy Mapping Compiler
Gathers verified statistics from active database for Phase 1 deliverable report.
"""

import sqlite3
import json

conn = sqlite3.connect('materialiq.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# 1. Table Counts
tables = [
    'categories', 'material_families', 'brands', 'units',
    'product_attribute_definitions', 'products', 'product_variants',
    'product_attribute_values', 'product_images', 'supplier_offers',
    'price_history', 'inventory', 'catalog_import_batches', 'catalog_import_rows',
    'materials', 'suppliers', 'price_records', 'project_estimates',
    'estimate_items', 'business_profile', 'source_registry'
]

counts = {}
for t in tables:
    c.execute(f"SELECT COUNT(*) FROM {t};")
    counts[t] = c.fetchone()[0]

print("=== VERIFIED ACTIVE DATABASE TABLE COUNTS ===")
for t, cnt in counts.items():
    print(f" - {t}: {cnt} rows")

# 2. Legacy Materials Mapping Status
c.execute("""
    SELECT m.id, m.name, m.category, m.brand, m.unit, m.data_origin,
           m.master_product_id, m.master_variant_id,
           p.name as prod_name, p.sku as prod_sku,
           c.name as cat_name,
           b.name as brand_name
    FROM materials m
    LEFT JOIN products p ON m.master_product_id = p.id
    LEFT JOIN categories c ON p.category_id = c.id
    LEFT JOIN brands b ON p.brand_id = b.id
    ORDER BY m.id ASC;
""")
legacy_map = [dict(r) for r in c.fetchall()]

# 3. Category Breakdown
c.execute("SELECT parent_id, COUNT(*) FROM categories GROUP BY (parent_id IS NULL);")
print("\nCategory tree breakdown:", c.fetchall())

# 4. Supplier Offers Breakdown
c.execute("SELECT offer_type, COUNT(*) FROM supplier_offers GROUP BY offer_type;")
print("Offers by type:", c.fetchall())

# 5. Price History Count
c.execute("SELECT COUNT(*) FROM price_history;")
print("Price history observations:", c.fetchone()[0])

conn.close()

with open("backups/legacy_materials_mapping.json", "w", encoding="utf-8") as f:
    json.dump(legacy_map, f, indent=2)

print("\nLegacy mapping exported to backups/legacy_materials_mapping.json")
