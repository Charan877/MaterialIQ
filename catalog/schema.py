"""
MaterialIQ Master Catalogue - Database Schema Definitions
Phase 1: Enterprise Data Model DDL
"""

SCHEMA_STATEMENTS = [
    # 1. Hierarchical Categories
    """
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        slug TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        parent_id INTEGER,
        description TEXT,
        icon TEXT,
        display_order INTEGER DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE RESTRICT
    );
    """,

    # 2. Material Families (e.g., Black Galaxy Granite, Calacatta Marble, Birch Plywood)
    """
    CREATE TABLE IF NOT EXISTS material_families (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        description TEXT,
        geological_classification TEXT,
        typical_uses TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
    );
    """,

    # 3. Brands and Manufacturers
    """
    CREATE TABLE IF NOT EXISTS brands (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        slug TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        manufacturer_name TEXT,
        country_of_origin TEXT DEFAULT 'India',
        website_url TEXT,
        logo_path TEXT,
        description TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # 4. Standard Units Registry
    """
    CREATE TABLE IF NOT EXISTS units (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        unit_type TEXT NOT NULL CHECK (unit_type IN ('area', 'volume', 'length', 'count', 'weight', 'packaging')),
        conversion_factor_to_base REAL NOT NULL DEFAULT 1.0,
        base_unit_code TEXT NOT NULL,
        description TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # 5. Category-Specific Specification Attribute Definitions
    """
    CREATE TABLE IF NOT EXISTS product_attribute_definitions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER NOT NULL,
        attribute_code TEXT NOT NULL,
        attribute_name TEXT NOT NULL,
        data_type TEXT NOT NULL CHECK (data_type IN ('string', 'number', 'boolean', 'select', 'multi_select')),
        unit_code TEXT,
        is_required INTEGER DEFAULT 0,
        is_filterable INTEGER DEFAULT 1,
        options_json TEXT,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE (category_id, attribute_code),
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
    );
    """,

    # 6. Commercial Products
    """
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        brand_id INTEGER,
        category_id INTEGER NOT NULL,
        material_family_id INTEGER,
        model_number TEXT,
        sku TEXT,
        description TEXT,
        publication_status TEXT NOT NULL DEFAULT 'Published' CHECK (publication_status IN ('Draft', 'Pending Review', 'Published', 'Archived')),
        data_origin TEXT NOT NULL DEFAULT 'real' CHECK (data_origin IN ('real', 'sample', 'partner', 'indicative')),
        source_registry_id INTEGER,
        source_url TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (brand_id) REFERENCES brands(id) ON DELETE SET NULL,
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
        FOREIGN KEY (material_family_id) REFERENCES material_families(id) ON DELETE SET NULL,
        FOREIGN KEY (source_registry_id) REFERENCES source_registry(id) ON DELETE SET NULL
    );
    """,

    # 7. Product Variants (thickness, dimensions, finish, grade, packing)
    """
    CREATE TABLE IF NOT EXISTS product_variants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        variant_name TEXT NOT NULL,
        sku TEXT UNIQUE,
        dimensions TEXT,
        thickness TEXT,
        finish TEXT,
        color TEXT,
        grade TEXT,
        packing_spec TEXT,
        unit_id INTEGER,
        is_default INTEGER DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
        FOREIGN KEY (unit_id) REFERENCES units(id) ON DELETE SET NULL
    );
    """,

    # 8. Product and Variant Attribute Values
    """
    CREATE TABLE IF NOT EXISTS product_attribute_values (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        variant_id INTEGER,
        attribute_def_id INTEGER NOT NULL,
        value_text TEXT,
        value_number REAL,
        value_boolean INTEGER,
        value_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
        FOREIGN KEY (variant_id) REFERENCES product_variants(id) ON DELETE CASCADE,
        FOREIGN KEY (attribute_def_id) REFERENCES product_attribute_definitions(id) ON DELETE CASCADE
    );
    """,

    # 9. Product Images with Classifications & Provenance
    """
    CREATE TABLE IF NOT EXISTS product_images (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        variant_id INTEGER,
        image_path TEXT NOT NULL,
        original_source_url TEXT,
        photographer TEXT,
        copyright_owner TEXT,
        license_type TEXT NOT NULL DEFAULT 'Proprietary',
        attribution TEXT,
        image_type TEXT NOT NULL CHECK (image_type IN ('exact_product', 'verified_specimen', 'category_representative', 'installed_context', 'placeholder')),
        is_primary INTEGER DEFAULT 0,
        sort_order INTEGER DEFAULT 0,
        verification_status TEXT NOT NULL DEFAULT 'Verified' CHECK (verification_status IN ('Pending Review', 'Verified', 'Rejected', 'Placeholder')),
        alt_text TEXT,
        width INTEGER,
        height INTEGER,
        file_size_kb REAL,
        checksum TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
        FOREIGN KEY (variant_id) REFERENCES product_variants(id) ON DELETE SET NULL
    );
    """,

    # 10. Supplier Offers (Separates catalog product/variant from supplier quotation)
    """
    CREATE TABLE IF NOT EXISTS supplier_offers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        variant_id INTEGER,
        price REAL NOT NULL,
        currency TEXT NOT NULL DEFAULT 'INR',
        unit_id INTEGER,
        min_order_quantity REAL DEFAULT 1.0,
        stock_status TEXT NOT NULL DEFAULT 'In Stock' CHECK (stock_status IN ('In Stock', 'Made to Order', 'Out of Stock', 'Discontinued')),
        lead_time_days INTEGER DEFAULT 0,
        location TEXT,
        delivery_terms TEXT,
        commercial_conditions TEXT,
        offer_type TEXT NOT NULL CHECK (offer_type IN ('verified_quotation', 'indicative_price', 'demonstration_sample')),
        source_registry_id INTEGER,
        source_url TEXT,
        valid_from DATE,
        valid_until DATE,
        data_origin TEXT NOT NULL DEFAULT 'real' CHECK (data_origin IN ('real', 'sample', 'partner', 'indicative')),
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
        FOREIGN KEY (variant_id) REFERENCES product_variants(id) ON DELETE SET NULL,
        FOREIGN KEY (unit_id) REFERENCES units(id) ON DELETE SET NULL,
        FOREIGN KEY (source_registry_id) REFERENCES source_registry(id) ON DELETE SET NULL
    );
    """,

    # 11. Price History for Observations
    """
    CREATE TABLE IF NOT EXISTS price_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        offer_id INTEGER,
        product_id INTEGER NOT NULL,
        variant_id INTEGER,
        supplier_id INTEGER NOT NULL,
        price REAL NOT NULL,
        currency TEXT NOT NULL DEFAULT 'INR',
        unit_id INTEGER,
        recorded_date DATE NOT NULL,
        source_type TEXT NOT NULL,
        source_registry_id INTEGER,
        source_url TEXT,
        notes TEXT,
        data_origin TEXT NOT NULL DEFAULT 'real' CHECK (data_origin IN ('real', 'sample', 'partner', 'indicative')),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (offer_id) REFERENCES supplier_offers(id) ON DELETE SET NULL,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
        FOREIGN KEY (variant_id) REFERENCES product_variants(id) ON DELETE SET NULL,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE,
        FOREIGN KEY (unit_id) REFERENCES units(id) ON DELETE SET NULL,
        FOREIGN KEY (source_registry_id) REFERENCES source_registry(id) ON DELETE SET NULL
    );
    """,

    # 12. Supplier Inventory
    """
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        variant_id INTEGER,
        quantity_available REAL NOT NULL DEFAULT 0.0,
        unit_id INTEGER,
        warehouse_location TEXT,
        batch_number TEXT,
        last_checked_date DATE,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
        FOREIGN KEY (variant_id) REFERENCES product_variants(id) ON DELETE SET NULL,
        FOREIGN KEY (unit_id) REFERENCES units(id) ON DELETE SET NULL
    );
    """,

    # 13. Catalog Bulk Import Batches
    """
    CREATE TABLE IF NOT EXISTS catalog_import_batches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_number TEXT NOT NULL UNIQUE,
        filename TEXT NOT NULL,
        file_type TEXT NOT NULL CHECK (file_type IN ('csv', 'json')),
        total_rows INTEGER DEFAULT 0,
        valid_rows INTEGER DEFAULT 0,
        invalid_rows INTEGER DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'validating', 'completed', 'failed', 'rolled_back')),
        dry_run INTEGER DEFAULT 0,
        log_summary TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # 14. Catalog Bulk Import Rows (Detailed Audit & Error Logs)
    """
    CREATE TABLE IF NOT EXISTS catalog_import_rows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_id INTEGER NOT NULL,
        row_number INTEGER NOT NULL,
        raw_data_json TEXT NOT NULL,
        validation_errors_json TEXT,
        status TEXT NOT NULL CHECK (status IN ('valid', 'error', 'imported', 'skipped')),
        created_product_id INTEGER,
        created_variant_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (batch_id) REFERENCES catalog_import_batches(id) ON DELETE CASCADE
    );
    """
]

INDEX_STATEMENTS = [
    "CREATE INDEX IF NOT EXISTS idx_categories_parent ON categories(parent_id);",
    "CREATE INDEX IF NOT EXISTS idx_categories_slug ON categories(slug);",
    "CREATE INDEX IF NOT EXISTS idx_material_families_category ON material_families(category_id);",
    "CREATE INDEX IF NOT EXISTS idx_products_brand ON products(brand_id);",
    "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);",
    "CREATE INDEX IF NOT EXISTS idx_products_family ON products(material_family_id);",
    "CREATE INDEX IF NOT EXISTS idx_products_status ON products(publication_status);",
    "CREATE INDEX IF NOT EXISTS idx_variants_product ON product_variants(product_id);",
    "CREATE INDEX IF NOT EXISTS idx_attribute_values_product ON product_attribute_values(product_id);",
    "CREATE INDEX IF NOT EXISTS idx_attribute_values_def ON product_attribute_values(attribute_def_id);",
    "CREATE INDEX IF NOT EXISTS idx_images_product ON product_images(product_id);",
    "CREATE INDEX IF NOT EXISTS idx_images_variant ON product_images(variant_id);",
    "CREATE INDEX IF NOT EXISTS idx_supplier_offers_supplier ON supplier_offers(supplier_id);",
    "CREATE INDEX IF NOT EXISTS idx_supplier_offers_product ON supplier_offers(product_id);",
    "CREATE INDEX IF NOT EXISTS idx_supplier_offers_variant ON supplier_offers(variant_id);",
    "CREATE INDEX IF NOT EXISTS idx_price_history_offer ON price_history(offer_id);",
    "CREATE INDEX IF NOT EXISTS idx_price_history_product ON price_history(product_id);",
    "CREATE INDEX IF NOT EXISTS idx_price_history_date ON price_history(recorded_date);",
    "CREATE INDEX IF NOT EXISTS idx_import_rows_batch ON catalog_import_rows(batch_id);"
]
