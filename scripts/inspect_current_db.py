import sqlite3
import json

conn = sqlite3.connect('materialiq.db')
c = conn.cursor()

c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = [row[0] for row in c.fetchall()]
print("Existing tables in materialiq.db:", tables)

table_counts = {}
for t in tables:
    if t != 'sqlite_sequence':
        c.execute(f"SELECT COUNT(*) FROM {t};")
        cnt = c.fetchone()[0]
        table_counts[t] = cnt
        print(f"Table {t}: {cnt} rows")

print("\n--- SCHEMA DETAILS ---")
for t in tables:
    if t != 'sqlite_sequence':
        c.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{t}';")
        sql = c.fetchone()[0]
        print(f"--- {t} ---")
        print(sql)
        print()

# Check foreign keys
c.execute("PRAGMA foreign_key_list(price_records);")
print("Foreign keys in price_records:", c.fetchall())

c.execute("PRAGMA foreign_key_list(estimate_items);")
print("Foreign keys in estimate_items:", c.fetchall())

# Check source_registry contents
if 'source_registry' in tables:
    c.execute("SELECT id, name, source_type, website_url FROM source_registry;")
    print("\nSource registry entries:", c.fetchall())

conn.close()
