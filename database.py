import sqlite3
import os
from config import Config

def get_db():
    """Create and return a database connection with row access by column name."""
    conn = sqlite3.connect(Config.DATABASE_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Initialize database tables and indexes if they do not exist."""
    conn = get_db()
    cursor = conn.cursor()

    # Materials table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        brand TEXT,
        specification TEXT,
        unit TEXT NOT NULL,
        description TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Suppliers table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact_person TEXT,
        phone TEXT,
        email TEXT,
        location TEXT,
        notes TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Price Records table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS price_records (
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
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE CASCADE,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
    );
    """)

    # Project Estimates table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS project_estimates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_name TEXT NOT NULL,
        client_name TEXT,
        location TEXT,
        status TEXT DEFAULT 'Draft',
        notes TEXT,
        total_cost REAL DEFAULT 0.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Estimate Items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS estimate_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        estimate_id INTEGER NOT NULL,
        material_id INTEGER NOT NULL,
        supplier_id INTEGER,
        quantity REAL NOT NULL,
        unit TEXT NOT NULL,
        unit_price REAL NOT NULL,
        total_price REAL NOT NULL,
        notes TEXT,
        FOREIGN KEY (estimate_id) REFERENCES project_estimates(id) ON DELETE CASCADE,
        FOREIGN KEY (material_id) REFERENCES materials(id),
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
    );
    """)

    # Business Profile table (Marva Granites & Marbles)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS business_profile (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL DEFAULT 'Marva Granites & Marbles',
        tagline TEXT DEFAULT 'Intelligent Price Forecasting for Interior Businesses',
        gstin TEXT,
        address TEXT,
        phone TEXT,
        email TEXT,
        website TEXT,
        categories TEXT DEFAULT 'Granite, Marble, and Interior Materials',
        logo_path TEXT DEFAULT '/static/img/marva_logo.svg',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Source Registry table for verifiable data provenance
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS source_registry (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        source_type TEXT NOT NULL,
        website_url TEXT NOT NULL,
        organization_type TEXT,
        location TEXT,
        reliability_score TEXT,
        last_accessed DATE,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Seed initial business profile if empty (do not invent unprovided details)
    cursor.execute("SELECT COUNT(*) FROM business_profile;")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO business_profile (name, tagline, gstin, address, phone, email, website, categories, logo_path)
        VALUES ('Marva Granites & Marbles', 
                'Intelligent Price Forecasting for Interior Businesses', 
                NULL, NULL, NULL, NULL, NULL, 
                'Granite, Marble, and Interior Materials', 
                '/static/img/marva_logo.svg');
        """)

    # Gracefully add provenance columns to materials table if missing
    cursor.execute("PRAGMA table_info(materials);")
    mat_cols = [row[1] for row in cursor.fetchall()]
    if 'finish' not in mat_cols:
        cursor.execute("ALTER TABLE materials ADD COLUMN finish TEXT;")
    if 'dimensions' not in mat_cols:
        cursor.execute("ALTER TABLE materials ADD COLUMN dimensions TEXT;")
    if 'image_path' not in mat_cols:
        cursor.execute("ALTER TABLE materials ADD COLUMN image_path TEXT;")
    if 'image_attribution' not in mat_cols:
        cursor.execute("ALTER TABLE materials ADD COLUMN image_attribution TEXT;")
    if 'image_license' not in mat_cols:
        cursor.execute("ALTER TABLE materials ADD COLUMN image_license TEXT;")
    if 'source_url' not in mat_cols:
        cursor.execute("ALTER TABLE materials ADD COLUMN source_url TEXT;")
    if 'data_origin' not in mat_cols:
        cursor.execute("ALTER TABLE materials ADD COLUMN data_origin TEXT DEFAULT 'sample';")

    # Gracefully add provenance columns to suppliers table if missing
    cursor.execute("PRAGMA table_info(suppliers);")
    sup_cols = [row[1] for row in cursor.fetchall()]
    if 'website' not in sup_cols:
        cursor.execute("ALTER TABLE suppliers ADD COLUMN website TEXT;")
    if 'address' not in sup_cols:
        cursor.execute("ALTER TABLE suppliers ADD COLUMN address TEXT;")
    if 'supplier_type' not in sup_cols:
        cursor.execute("ALTER TABLE suppliers ADD COLUMN supplier_type TEXT;")
    if 'source_url' not in sup_cols:
        cursor.execute("ALTER TABLE suppliers ADD COLUMN source_url TEXT;")
    if 'data_origin' not in sup_cols:
        cursor.execute("ALTER TABLE suppliers ADD COLUMN data_origin TEXT DEFAULT 'sample';")

    # Gracefully add provenance columns to price_records table if missing
    cursor.execute("PRAGMA table_info(price_records);")
    price_cols = [row[1] for row in cursor.fetchall()]
    if 'source_url' not in price_cols:
        cursor.execute("ALTER TABLE price_records ADD COLUMN source_url TEXT;")
    if 'source_name' not in price_cols:
        cursor.execute("ALTER TABLE price_records ADD COLUMN source_name TEXT;")
    if 'data_origin' not in price_cols:
        cursor.execute("ALTER TABLE price_records ADD COLUMN data_origin TEXT DEFAULT 'sample';")
    if 'conditions' not in price_cols:
        cursor.execute("ALTER TABLE price_records ADD COLUMN conditions TEXT;")

    # Indexes for performance and quick analytics lookups
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_prices_material ON price_records(material_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_prices_supplier ON price_records(supplier_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_prices_date ON price_records(recorded_date);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_materials_category ON materials(category);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_estimate_items_estimate ON estimate_items(estimate_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_materials_origin ON materials(data_origin);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_prices_origin ON price_records(data_origin);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_suppliers_origin ON suppliers(data_origin);")

    conn.commit()
    conn.close()

    # Run additive master catalogue migrations and synchronization
    try:
        from catalog.migrator import run_migrations
        run_migrations()
    except Exception as e:
        print(f"Notice: Master catalogue migration deferred ({e})")

if __name__ == '__main__':
    init_db()
    print("Database schema successfully initialized.")
