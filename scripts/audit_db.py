import sqlite3
import json

conn = sqlite3.connect('materialiq.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;").fetchall()]
print("=== DATABASE TABLES & ROW COUNTS ===")
for t in tables:
    schema = cur.execute(f"SELECT sql FROM sqlite_master WHERE name='{t}';").fetchone()[0]
    count = cur.execute(f"SELECT COUNT(*) FROM {t};").fetchone()[0]
    print(f"\n--- {t} (Count: {count}) ---")
    print(schema)

# 1. Materials Breakdown
print("\n=== MATERIALS BY CATEGORY ===")
for r in cur.execute("SELECT category, COUNT(*) as c FROM materials GROUP BY category ORDER BY c DESC;").fetchall():
    print(f"  {r['category']}: {r['c']}")

print("\n=== SAMPLE MATERIALS (first 5) ===")
for r in cur.execute("SELECT id, name, category, brand, unit, is_active FROM materials LIMIT 5;").fetchall():
    print(dict(r))

# 2. Suppliers
print("\n=== SUPPLIERS (all) ===")
for r in cur.execute("SELECT id, name, contact_person, phone, email, location FROM suppliers;").fetchall():
    print(dict(r))

# 3. Price Records
print("\n=== PRICE RECORDS AUDIT ===")
pr_stats = cur.execute("""
    SELECT 
        COUNT(*) as total,
        SUM(CASE WHEN is_sample = 1 THEN 1 ELSE 0 END) as sample_count,
        SUM(CASE WHEN is_sample = 0 THEN 1 ELSE 0 END) as verified_count,
        MIN(recorded_date) as earliest_date,
        MAX(recorded_date) as latest_date
    FROM price_records;
""").fetchone()
print(dict(pr_stats))

print("\n=== PRICE UNITS USED ===")
for r in cur.execute("SELECT unit, currency, COUNT(*) as c FROM price_records GROUP BY unit, currency;").fetchall():
    print(dict(r))

print("\n=== SOURCE TYPES IN PRICE RECORDS ===")
for r in cur.execute("SELECT source_type, COUNT(*) as c FROM price_records GROUP BY source_type;").fetchall():
    print(dict(r))

# 4. Project Estimates
print("\n=== PROJECT ESTIMATES ===")
for r in cur.execute("SELECT id, project_name, client_name, location, total_cost, status, created_at FROM project_estimates;").fetchall():
    print(dict(r))

# 5. Business Profile
print("\n=== BUSINESS PROFILE ===")
for r in cur.execute("SELECT * FROM business_profile;").fetchall():
    print(dict(r))

# 6. Duplicate Checks
print("\n=== DUPLICATE MATERIAL NAMES ===")
dupes = cur.execute("SELECT name, COUNT(*) as c FROM materials GROUP BY LOWER(name) HAVING c > 1;").fetchall()
print(f"Duplicates found: {len(dupes)}")
for d in dupes:
    print(dict(d))

conn.close()
