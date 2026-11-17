import sqlite3
from database import get_db, init_db

def seed_database(force=False):
    """Seed realistic demonstration data for interior businesses."""
    init_db()
    conn = get_db()
    cursor = conn.cursor()

    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM materials;")
    material_count = cursor.fetchone()[0]

    if material_count > 0 and not force:
        print(f"Database already contains {material_count} materials. Skipping seeding.")
        conn.close()
        return

    if force:
        print("Clearing existing records for re-seeding...")
        cursor.execute("DELETE FROM estimate_items;")
        cursor.execute("DELETE FROM project_estimates;")
        cursor.execute("DELETE FROM price_records;")
        cursor.execute("DELETE FROM suppliers;")
        cursor.execute("DELETE FROM materials;")
        try:
            cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('materials', 'suppliers', 'price_records', 'project_estimates', 'estimate_items');")
        except sqlite3.OperationalError:
            pass
        conn.commit()

    # Ensure business_profile row exists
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

    print("Inserting sample interior materials...")
    sample_materials = [
        # (name, category, brand, specification, unit, finish, dimensions, description)
        ("Commercial Plywood 18mm MR Grade", "Plywood", "CenturyPly", "IS 303 Moisture Resistant, 8x4 ft", "sq.ft", "Standard Matte", "8x4 ft sheet", "Standard moisture resistant commercial grade plywood for wardrobes and bedroom storage."),
        ("Marine Grade Plywood 19mm BWP 710", "Plywood", "Greenply", "IS 710 Boiling Water Proof, Gurjan core", "sq.ft", "Calibrated Raw", "8x4 ft sheet", "Premium water proof plywood recommended for modular kitchen carcasses and bathroom vanities."),
        ("Calibrated Plywood 16mm", "Plywood", "Kitply", "Uniform thickness calibration, hardwood core", "sq.ft", "Calibrated Smooth", "8x4 ft sheet", "Precision thickness calibrated ply suitable for CNC routing and laminate pressing."),
        ("Interior Grade Prelam MDF 12mm", "MDF Boards", "Action TESA", "E1 Grade, both side textured woodgrain", "sq.ft", "Woodgrain Textured", "8x4 ft sheet", "Pre-laminated medium density fiberboard for wall paneling, display shelving, and dry-area shutters."),
        ("Exterior Grade HDF 18mm HMR", "MDF Boards", "Greenpanel", "High Moisture Resistance, high density >850 kg/m3", "sq.ft", "Smooth Sanded", "8x4 ft sheet", "High-density water resistant fiberboard ideal for bathroom vanity fascias and kitchen shutters."),
        ("1.0mm Decorative Suede Laminate", "Laminates", "Merino", "1.0mm thickness, scratch-resistant suede finish, 8x4 ft", "sheet", "Suede Finish", "8x4 ft sheet", "Premium interior decorative surface laminate for wardrobe shutters and study desk surfaces."),
        ("1.0mm High Gloss Acrylic-Feel Laminate", "Laminates", "Royale Touche", "1.0mm thickness, anti-fingerprint high gloss, 8x4 ft", "sheet", "High Gloss Acrylic", "8x4 ft sheet", "Luxury high gloss laminate designed for kitchen overhead units and feature wall panels."),
        ("0.8mm Off-White Balancing Liner", "Laminates", "CenturyLaminates", "0.8mm internal liner laminate, 8x4 ft", "sheet", "Matte Liner", "8x4 ft sheet", "Cost-effective backing and inner wardrobe carcass lining laminate."),
        ("Vitrified Floor Tiles 600x600mm", "Tiles", "Kajaria", "Double Charged, Nano polished, rectified edge", "sq.ft", "Nano Polished", "600x600mm tile", "Heavy duty vitrified floor tiles with stain resistance for living and dining areas."),
        ("Glazed Digital Ceramic Wall Tiles 300x600mm", "Tiles", "Somany", "Glossy finish, 9mm thickness, stain-guard", "sq.ft", "Digital Glossy", "300x600mm tile", "Modern digital glazed wall tiles for kitchen backsplashes and master washroom dado."),
        ("Soft-Close Concealed Hinges (0 Crank)", "Hardware", "Hettich", "Sensys 8645i with integrated silent damping, nickel plated", "pair", "Nickel Plated", "Standard 35mm cup", "Premium soft-closing hinges for standard overlay cabinet doors."),
        ("Telescopic Ball Bearing Drawer Slides 18 inch", "Hardware", "Ebco", "45 kg load capacity, zinc-coated cold rolled steel", "pair", "Zinc Coated", "18 inch channel", "Heavy-duty full extension runner for kitchen pots-and-pans drawers."),
        ("Matte Black Architectural Profile Handle 160mm", "Hardware", "Hafele", "Solid aluminium alloy, anodized matte black", "piece", "Anodized Matte Black", "160mm length", "Contemporary slim pull handle for modern modular wardrobe doors and drawers."),
        ("Royale Luxury Acrylic Emulsion Paint", "Paints & Finishes", "Asian Paints", "Teflon surface protector, anti-bacterial sheen finish", "liter", "Soft Sheen", "Standard packaging", "Top-tier washable interior wall paint with soft sheen and vibrant color retention."),
        ("Water-Based Interior Wall Primer", "Paints & Finishes", "Dulux", "High opacity, anti-efflorescence formulation", "liter", "Smooth Matte", "Standard packaging", "Undercoat sealer ensuring excellent bonding between plaster wall and finish paint."),
        ("Clear Toughened Glass 10mm", "Glass", "Saint-Gobain", "Thermal tempered safety glass, polished pencil edges", "sq.ft", "Toughened Pencil Polished", "10mm thick panel", "Impact-resistant frameless glass partition for shower enclosures and office cabins."),

        # Granite and Marble materials for Marva Granites & Marbles catalog
        ("Black Galaxy Granite 18mm Slab", "Granite", "South Indian Quarries", "First Choice South Indian Black Galaxy with golden bronzite flecks, 18mm thickness", "sq.ft", "Mirror Polished", "Cutter slab (approx 8x3 ft)", "Premium dense natural granite for kitchen counters, islands, and high-traffic interior flooring."),
        ("Tan Brown Granite 20mm Slab", "Granite", "Telangana Stones", "Uniform crystalline structure, 20mm thickness, high load-bearing", "sq.ft", "Flamed / Leather", "Slab (approx 9x3.5 ft)", "Rich earthy brown natural granite suitable for exterior cladding, kitchen counters, and vanity tops."),
        ("Italian Botticino Classico Marble 20mm", "Marble", "Italian Importers", "Imported Italian beige marble with delicate light veins, 20mm thickness", "sq.ft", "Honed Satin", "Gang-saw slab (approx 10x6 ft)", "Luxurious compact Italian marble with warm ivory tones for living area flooring and master bath cladding."),
        ("Makrana Pure White Marble 18mm", "Marble", "Rajasthan Quarries", "Traditional pristine Makrana white calcite marble, 18mm thickness", "sq.ft", "Diamond Polished", "Cut slab (approx 7x4 ft)", "Heritage Indian natural white marble known for translucent luster and timeless beauty."),
        ("Calacatta Gold Imported Marble 20mm", "Marble", "Carrara Stones", "Exclusive Italian white marble with bold warm grey and amber veins, 20mm", "sq.ft", "Bookmatched Polish", "Gang-saw slab (approx 10x6 ft)", "Ultra-luxury statement bookmatched marble for feature walls, executive entrance lobbies, and master suites.")
    ]

    cursor.executemany("""
    INSERT INTO materials (name, category, brand, specification, unit, finish, dimensions, description)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, sample_materials)

    print("Inserting sample suppliers...")
    sample_suppliers = [
        # (name, contact_person, phone, email, location, notes)
        ("TimberCraft Materials & Ply Depot", "Vikram Patel", "+91 98450 12345", "sales@timbercraftblr.com", "Whitefield Industrial Area, Bangalore", "Primary distributor for CenturyPly and Greenply. Offers 30-day credit terms on bulk orders."),
        ("Apex Hardware & Architectural Fittings", "Suresh Shenoy", "+91 98860 54321", "apex.hardware@gmail.com", "SP Road / City Market, Bangalore", "Authorized channel partner for Hettich, Hafele, and Ebco fittings. Prompt same-day dispatch."),
        ("SurfaceStyle Laminates & Panels", "Meera Hegde", "+91 97410 98765", "inquiries@surfacestyle.in", "Rajajinagar Industrial Town, Bangalore", "Extensive collection of Merino and Royale Touche laminates. Sample swatches provided."),
        ("Regal Ceramica & Tile Studio", "Naveen Kumar", "+91 99001 11223", "orders@regalceramica.co.in", "Koramangala 100ft Road, Bangalore", "Direct dealer for Kajaria, Somany, and premium Italian imported tiles and stones."),
        ("Metro Ply & Timber Solutions", "Rajesh Gowda", "+91 98440 33445", "metro.plywood@outlook.com", "Bommasandra Industrial Area, Bangalore", "Wholesale timber and plywood dealer. Competitive pricing on full-truckload plywood shipments."),
        ("ColorPalette Paints & Coatings", "Anand Kulkarni", "+91 98110 77889", "sales@colorpaletteblr.com", "Indiranagar 12th Main, Bangalore", "Stockist for Asian Paints Royale, Dulux, and Berger protective primers."),
        ("Deccan Natural Stones & Granites Depot", "Karthik Reddy", "+91 98455 67890", "sales@deccanstone.in", "Jigani Industrial Area (Granite Hub), Bangalore", "Direct quarry processor for South Indian Black Galaxy, Tan Brown, and imported marble gang-saw slabs.")
    ]

    cursor.executemany("""
    INSERT INTO suppliers (name, contact_person, phone, email, location, notes)
    VALUES (?, ?, ?, ?, ?, ?);
    """, sample_suppliers)

    # Fetch IDs
    cursor.execute("SELECT id, name FROM materials;")
    mat_map = {row["name"]: row["id"] for row in cursor.fetchall()}

    cursor.execute("SELECT id, name FROM suppliers;")
    sup_map = {row["name"]: row["id"] for row in cursor.fetchall()}

    print("Inserting realistic historical price tracking records (simulated sample quotations)...")
    # Historical price records across months (April 2026 - October 2026)
    sample_price_records = [
        # Commercial Plywood 18mm MR Grade (sq.ft)
        (mat_map["Commercial Plywood 18mm MR Grade"], sup_map["TimberCraft Materials & Ply Depot"], 92.00, "sq.ft", "2026-04-10", "Quotation", "Sample quotation record - baseline 2026Q2"),
        (mat_map["Commercial Plywood 18mm MR Grade"], sup_map["TimberCraft Materials & Ply Depot"], 94.50, "sq.ft", "2026-06-15", "Quotation", "Sample quotation record - timber freight adjustment"),
        (mat_map["Commercial Plywood 18mm MR Grade"], sup_map["TimberCraft Materials & Ply Depot"], 95.00, "sq.ft", "2026-08-20", "Invoice", "Sample invoice - monsoon warehouse stock"),
        (mat_map["Commercial Plywood 18mm MR Grade"], sup_map["TimberCraft Materials & Ply Depot"], 98.00, "sq.ft", "2026-10-05", "Quotation", "Sample quotation - recent timber price revision"),
        (mat_map["Commercial Plywood 18mm MR Grade"], sup_map["Metro Ply & Timber Solutions"], 90.50, "sq.ft", "2026-04-12", "Price List", "Sample catalogue list price"),
        (mat_map["Commercial Plywood 18mm MR Grade"], sup_map["Metro Ply & Timber Solutions"], 93.00, "sq.ft", "2026-07-02", "Quotation", "Sample formal quotation"),
        (mat_map["Commercial Plywood 18mm MR Grade"], sup_map["Metro Ply & Timber Solutions"], 96.50, "sq.ft", "2026-10-02", "Quotation", "Sample seasonal quotation"),

        # Marine Grade Plywood 19mm BWP 710 (sq.ft)
        (mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["TimberCraft Materials & Ply Depot"], 128.00, "sq.ft", "2026-04-05", "Quotation", "Sample baseline quotation"),
        (mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["TimberCraft Materials & Ply Depot"], 132.00, "sq.ft", "2026-06-18", "Quotation", "Sample resin & chemical surcharge"),
        (mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["TimberCraft Materials & Ply Depot"], 135.00, "sq.ft", "2026-08-25", "Invoice", "Sample verified invoice"),
        (mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["TimberCraft Materials & Ply Depot"], 139.00, "sq.ft", "2026-10-08", "Quotation", "Sample latest quotation"),
        (mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["Metro Ply & Timber Solutions"], 126.00, "sq.ft", "2026-04-15", "Phone Inquiry", "Sample inquiry notes"),
        (mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["Metro Ply & Timber Solutions"], 130.00, "sq.ft", "2026-07-10", "Quotation", "Sample quotation"),
        (mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["Metro Ply & Timber Solutions"], 136.00, "sq.ft", "2026-09-28", "Quotation", "Sample quotation"),

        # Calibrated Plywood 16mm (sq.ft)
        (mat_map["Calibrated Plywood 16mm"], sup_map["TimberCraft Materials & Ply Depot"], 105.00, "sq.ft", "2026-05-10", "Quotation", "Sample quote"),
        (mat_map["Calibrated Plywood 16mm"], sup_map["TimberCraft Materials & Ply Depot"], 108.50, "sq.ft", "2026-08-15", "Quotation", "Sample quote"),
        (mat_map["Calibrated Plywood 16mm"], sup_map["TimberCraft Materials & Ply Depot"], 112.00, "sq.ft", "2026-10-01", "Quotation", "Sample quote"),

        # Interior Grade Prelam MDF 12mm (sq.ft)
        (mat_map["Interior Grade Prelam MDF 12mm"], sup_map["TimberCraft Materials & Ply Depot"], 58.00, "sq.ft", "2026-04-20", "Price List", "Sample price list"),
        (mat_map["Interior Grade Prelam MDF 12mm"], sup_map["TimberCraft Materials & Ply Depot"], 60.00, "sq.ft", "2026-07-15", "Quotation", "Sample quotation"),
        (mat_map["Interior Grade Prelam MDF 12mm"], sup_map["TimberCraft Materials & Ply Depot"], 63.50, "sq.ft", "2026-09-30", "Quotation", "Sample quotation"),
        (mat_map["Interior Grade Prelam MDF 12mm"], sup_map["Metro Ply & Timber Solutions"], 57.00, "sq.ft", "2026-05-02", "Quotation", "Sample quote"),
        (mat_map["Interior Grade Prelam MDF 12mm"], sup_map["Metro Ply & Timber Solutions"], 61.00, "sq.ft", "2026-10-03", "Quotation", "Sample quote"),

        # Exterior Grade HDF 18mm HMR (sq.ft)
        (mat_map["Exterior Grade HDF 18mm HMR"], sup_map["TimberCraft Materials & Ply Depot"], 82.00, "sq.ft", "2026-04-18", "Quotation", "Sample quote"),
        (mat_map["Exterior Grade HDF 18mm HMR"], sup_map["TimberCraft Materials & Ply Depot"], 85.00, "sq.ft", "2026-07-22", "Quotation", "Sample quote"),
        (mat_map["Exterior Grade HDF 18mm HMR"], sup_map["TimberCraft Materials & Ply Depot"], 88.00, "sq.ft", "2026-10-06", "Quotation", "Sample quote"),

        # 1.0mm Decorative Suede Laminate (sheet)
        (mat_map["1.0mm Decorative Suede Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 1450.00, "sheet", "2026-04-02", "Price List", "Sample catalogue rate"),
        (mat_map["1.0mm Decorative Suede Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 1480.00, "sheet", "2026-06-20", "Quotation", "Sample formal quotation"),
        (mat_map["1.0mm Decorative Suede Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 1520.00, "sheet", "2026-08-14", "Invoice", "Sample billing record"),
        (mat_map["1.0mm Decorative Suede Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 1550.00, "sheet", "2026-10-07", "Quotation", "Sample recent quotation"),
        (mat_map["1.0mm Decorative Suede Laminate"], sup_map["Apex Hardware & Architectural Fittings"], 1490.00, "sheet", "2026-05-15", "Quotation", "Sample quotation"),
        (mat_map["1.0mm Decorative Suede Laminate"], sup_map["Apex Hardware & Architectural Fittings"], 1540.00, "sheet", "2026-09-22", "Quotation", "Sample quote"),

        # 1.0mm High Gloss Acrylic-Feel Laminate (sheet)
        (mat_map["1.0mm High Gloss Acrylic-Feel Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 2100.00, "sheet", "2026-04-10", "Quotation", "Sample quotation"),
        (mat_map["1.0mm High Gloss Acrylic-Feel Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 2180.00, "sheet", "2026-07-15", "Quotation", "Sample quotation"),
        (mat_map["1.0mm High Gloss Acrylic-Feel Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 2250.00, "sheet", "2026-10-04", "Quotation", "Sample quotation"),

        # 0.8mm Off-White Balancing Liner (sheet)
        (mat_map["0.8mm Off-White Balancing Liner"], sup_map["SurfaceStyle Laminates & Panels"], 620.00, "sheet", "2026-04-12", "Price List", "Sample rate"),
        (mat_map["0.8mm Off-White Balancing Liner"], sup_map["SurfaceStyle Laminates & Panels"], 640.00, "sheet", "2026-07-18", "Quotation", "Sample quote"),
        (mat_map["0.8mm Off-White Balancing Liner"], sup_map["SurfaceStyle Laminates & Panels"], 670.00, "sheet", "2026-10-01", "Quotation", "Sample quote"),
        (mat_map["0.8mm Off-White Balancing Liner"], sup_map["TimberCraft Materials & Ply Depot"], 630.00, "sheet", "2026-05-20", "Quotation", "Sample quote"),
        (mat_map["0.8mm Off-White Balancing Liner"], sup_map["TimberCraft Materials & Ply Depot"], 660.00, "sheet", "2026-09-25", "Quotation", "Sample quote"),

        # Vitrified Floor Tiles 600x600mm (sq.ft)
        (mat_map["Vitrified Floor Tiles 600x600mm"], sup_map["Regal Ceramica & Tile Studio"], 62.00, "sq.ft", "2026-04-08", "Quotation", "Sample baseline"),
        (mat_map["Vitrified Floor Tiles 600x600mm"], sup_map["Regal Ceramica & Tile Studio"], 64.50, "sq.ft", "2026-07-12", "Quotation", "Sample quote"),
        (mat_map["Vitrified Floor Tiles 600x600mm"], sup_map["Regal Ceramica & Tile Studio"], 67.00, "sq.ft", "2026-10-02", "Quotation", "Sample quote"),

        # Glazed Digital Ceramic Wall Tiles 300x600mm (sq.ft)
        (mat_map["Glazed Digital Ceramic Wall Tiles 300x600mm"], sup_map["Regal Ceramica & Tile Studio"], 48.00, "sq.ft", "2026-04-14", "Quotation", "Sample quote"),
        (mat_map["Glazed Digital Ceramic Wall Tiles 300x600mm"], sup_map["Regal Ceramica & Tile Studio"], 50.00, "sq.ft", "2026-07-20", "Quotation", "Sample quote"),
        (mat_map["Glazed Digital Ceramic Wall Tiles 300x600mm"], sup_map["Regal Ceramica & Tile Studio"], 53.00, "sq.ft", "2026-10-05", "Quotation", "Sample quote"),

        # Soft-Close Concealed Hinges (0 Crank) (pair)
        (mat_map["Soft-Close Concealed Hinges (0 Crank)"], sup_map["Apex Hardware & Architectural Fittings"], 195.00, "pair", "2026-04-05", "Price List", "Sample rate"),
        (mat_map["Soft-Close Concealed Hinges (0 Crank)"], sup_map["Apex Hardware & Architectural Fittings"], 205.00, "pair", "2026-07-08", "Quotation", "Sample quote"),
        (mat_map["Soft-Close Concealed Hinges (0 Crank)"], sup_map["Apex Hardware & Architectural Fittings"], 215.00, "pair", "2026-09-29", "Quotation", "Sample quote"),

        # Telescopic Ball Bearing Drawer Slides 18 inch (pair)
        (mat_map["Telescopic Ball Bearing Drawer Slides 18 inch"], sup_map["Apex Hardware & Architectural Fittings"], 420.00, "pair", "2026-04-11", "Quotation", "Sample quote"),
        (mat_map["Telescopic Ball Bearing Drawer Slides 18 inch"], sup_map["Apex Hardware & Architectural Fittings"], 435.00, "pair", "2026-07-16", "Quotation", "Sample quote"),
        (mat_map["Telescopic Ball Bearing Drawer Slides 18 inch"], sup_map["Apex Hardware & Architectural Fittings"], 450.00, "pair", "2026-10-04", "Quotation", "Sample quote"),

        # Matte Black Architectural Profile Handle 160mm (piece)
        (mat_map["Matte Black Architectural Profile Handle 160mm"], sup_map["Apex Hardware & Architectural Fittings"], 140.00, "piece", "2026-05-01", "Quotation", "Sample quote"),
        (mat_map["Matte Black Architectural Profile Handle 160mm"], sup_map["Apex Hardware & Architectural Fittings"], 145.00, "piece", "2026-08-10", "Quotation", "Sample quote"),
        (mat_map["Matte Black Architectural Profile Handle 160mm"], sup_map["Apex Hardware & Architectural Fittings"], 150.00, "piece", "2026-10-06", "Quotation", "Sample quote"),

        # Royale Luxury Acrylic Emulsion Paint (liter)
        (mat_map["Royale Luxury Acrylic Emulsion Paint"], sup_map["ColorPalette Paints & Coatings"], 440.00, "liter", "2026-04-05", "Price List", "Sample catalogue price"),
        (mat_map["Royale Luxury Acrylic Emulsion Paint"], sup_map["ColorPalette Paints & Coatings"], 455.00, "liter", "2026-07-01", "Quotation", "Sample quote"),
        (mat_map["Royale Luxury Acrylic Emulsion Paint"], sup_map["ColorPalette Paints & Coatings"], 470.00, "liter", "2026-10-03", "Quotation", "Sample quote"),

        # Water-Based Interior Wall Primer (liter)
        (mat_map["Water-Based Interior Wall Primer"], sup_map["ColorPalette Paints & Coatings"], 135.00, "liter", "2026-04-08", "Quotation", "Sample quote"),
        (mat_map["Water-Based Interior Wall Primer"], sup_map["ColorPalette Paints & Coatings"], 142.00, "liter", "2026-07-05", "Quotation", "Sample quote"),
        (mat_map["Water-Based Interior Wall Primer"], sup_map["ColorPalette Paints & Coatings"], 148.00, "liter", "2026-09-25", "Quotation", "Sample quote"),

        # Clear Toughened Glass 10mm (sq.ft)
        (mat_map["Clear Toughened Glass 10mm"], sup_map["Apex Hardware & Architectural Fittings"], 165.00, "sq.ft", "2026-04-15", "Quotation", "Sample quote"),
        (mat_map["Clear Toughened Glass 10mm"], sup_map["Apex Hardware & Architectural Fittings"], 172.00, "sq.ft", "2026-07-20", "Quotation", "Sample quote"),
        (mat_map["Clear Toughened Glass 10mm"], sup_map["Apex Hardware & Architectural Fittings"], 180.00, "sq.ft", "2026-10-08", "Quotation", "Sample quote"),

        # Black Galaxy Granite 18mm Slab (sq.ft)
        (mat_map["Black Galaxy Granite 18mm Slab"], sup_map["Deccan Natural Stones & Granites Depot"], 210.00, "sq.ft", "2026-04-14", "Quotation", "Sample quarry direct price - standard selection"),
        (mat_map["Black Galaxy Granite 18mm Slab"], sup_map["Deccan Natural Stones & Granites Depot"], 225.00, "sq.ft", "2026-07-18", "Quotation", "Sample diesel & quarry royalty adjustment"),
        (mat_map["Black Galaxy Granite 18mm Slab"], sup_map["Deccan Natural Stones & Granites Depot"], 240.00, "sq.ft", "2026-10-04", "Quotation", "Sample first-choice compact gang-saw rate"),
        (mat_map["Black Galaxy Granite 18mm Slab"], sup_map["Regal Ceramica & Tile Studio"], 235.00, "sq.ft", "2026-05-10", "Price List", "Sample retail showroom display rate"),
        (mat_map["Black Galaxy Granite 18mm Slab"], sup_map["Regal Ceramica & Tile Studio"], 250.00, "sq.ft", "2026-09-20", "Quotation", "Sample retail quotation"),

        # Tan Brown Granite 20mm Slab (sq.ft)
        (mat_map["Tan Brown Granite 20mm Slab"], sup_map["Deccan Natural Stones & Granites Depot"], 125.00, "sq.ft", "2026-04-20", "Quotation", "Sample baseline slab quotation"),
        (mat_map["Tan Brown Granite 20mm Slab"], sup_map["Deccan Natural Stones & Granites Depot"], 132.00, "sq.ft", "2026-08-12", "Invoice", "Sample verified billing rate"),
        (mat_map["Tan Brown Granite 20mm Slab"], sup_map["Deccan Natural Stones & Granites Depot"], 138.00, "sq.ft", "2026-10-06", "Quotation", "Sample latest quotation"),

        # Italian Botticino Classico Marble 20mm (sq.ft)
        (mat_map["Italian Botticino Classico Marble 20mm"], sup_map["Deccan Natural Stones & Granites Depot"], 360.00, "sq.ft", "2026-04-08", "Quotation", "Sample imported gang-saw slab rate"),
        (mat_map["Italian Botticino Classico Marble 20mm"], sup_map["Deccan Natural Stones & Granites Depot"], 380.00, "sq.ft", "2026-07-22", "Quotation", "Sample freight & custom duty adjustment"),
        (mat_map["Italian Botticino Classico Marble 20mm"], sup_map["Deccan Natural Stones & Granites Depot"], 395.00, "sq.ft", "2026-10-02", "Quotation", "Sample recent quotation"),
        (mat_map["Italian Botticino Classico Marble 20mm"], sup_map["Regal Ceramica & Tile Studio"], 410.00, "sq.ft", "2026-06-15", "Quotation", "Sample studio premium rate"),
        (mat_map["Italian Botticino Classico Marble 20mm"], sup_map["Regal Ceramica & Tile Studio"], 425.00, "sq.ft", "2026-10-05", "Quotation", "Sample studio quote"),

        # Makrana Pure White Marble 18mm (sq.ft)
        (mat_map["Makrana Pure White Marble 18mm"], sup_map["Deccan Natural Stones & Granites Depot"], 450.00, "sq.ft", "2026-04-12", "Price List", "Sample Makrana baseline"),
        (mat_map["Makrana Pure White Marble 18mm"], sup_map["Deccan Natural Stones & Granites Depot"], 480.00, "sq.ft", "2026-08-18", "Quotation", "Sample selected white grade"),
        (mat_map["Makrana Pure White Marble 18mm"], sup_map["Deccan Natural Stones & Granites Depot"], 510.00, "sq.ft", "2026-10-08", "Quotation", "Sample premium white quote"),

        # Calacatta Gold Imported Marble 20mm (sq.ft)
        (mat_map["Calacatta Gold Imported Marble 20mm"], sup_map["Deccan Natural Stones & Granites Depot"], 850.00, "sq.ft", "2026-04-15", "Quotation", "Sample luxury bookmatched quote"),
        (mat_map["Calacatta Gold Imported Marble 20mm"], sup_map["Deccan Natural Stones & Granites Depot"], 920.00, "sq.ft", "2026-07-30", "Quotation", "Sample currency exchange rate adjustment"),
        (mat_map["Calacatta Gold Imported Marble 20mm"], sup_map["Deccan Natural Stones & Granites Depot"], 980.00, "sq.ft", "2026-10-07", "Quotation", "Sample latest quotation")
    ]

    cursor.executemany("""
    INSERT INTO price_records (material_id, supplier_id, price, unit, recorded_date, source_type, notes, is_sample)
    VALUES (?, ?, ?, ?, ?, ?, ?, 1);
    """, sample_price_records)

    print("Inserting sample interior project estimates...")
    # Add a realistic sample project estimate
    cursor.execute("""
    INSERT INTO project_estimates (project_name, client_name, location, status, notes, total_cost)
    VALUES (?, ?, ?, ?, ?, ?);
    """, (
        "Palm Meadows Villa - Master Bedroom & Modular Kitchen",
        "Arun & Neha Sharma",
        "Whitefield, Bangalore",
        "Approved",
        "Sample project estimate for interior woodwork, kitchen carcass, and premium wall finishes. Excludes labour, transport, civil works, and GST.",
        258900.00
    ))
    estimate_id = cursor.lastrowid

    sample_items = [
        # (estimate_id, material_id, supplier_id, quantity, unit, unit_price, total_price, notes)
        (estimate_id, mat_map["Commercial Plywood 18mm MR Grade"], sup_map["TimberCraft Materials & Ply Depot"], 800, "sq.ft", 98.00, 78400.00, "Wardrobe carcase & internal shelving"),
        (estimate_id, mat_map["Marine Grade Plywood 19mm BWP 710"], sup_map["TimberCraft Materials & Ply Depot"], 450, "sq.ft", 139.00, 62550.00, "Kitchen modular base & sink vanity"),
        (estimate_id, mat_map["1.0mm Decorative Suede Laminate"], sup_map["SurfaceStyle Laminates & Panels"], 30, "sheet", 1550.00, 46500.00, "External wardrobe & bedroom panel shutters"),
        (estimate_id, mat_map["0.8mm Off-White Balancing Liner"], sup_map["SurfaceStyle Laminates & Panels"], 22, "sheet", 670.00, 14740.00, "Internal carcase liner"),
        (estimate_id, mat_map["Soft-Close Concealed Hinges (0 Crank)"], sup_map["Apex Hardware & Architectural Fittings"], 48, "pair", 215.00, 10320.00, "Cabinet shutter soft-closing hinges"),
        (estimate_id, mat_map["Telescopic Ball Bearing Drawer Slides 18 inch"], sup_map["Apex Hardware & Architectural Fittings"], 14, "pair", 450.00, 6300.00, "Tandem & deep drawer slides"),
        (estimate_id, mat_map["Royale Luxury Acrylic Emulsion Paint"], sup_map["ColorPalette Paints & Coatings"], 60, "liter", 470.00, 28200.00, "Master bedroom & passage walls coating"),
        (estimate_id, mat_map["Clear Toughened Glass 10mm"], sup_map["Apex Hardware & Architectural Fittings"], 66, "sq.ft", 180.00, 11890.00, "Master bathroom shower partition glass")
    ]

    # Recalculate true sum
    total_cost = sum(item[3] * item[5] for item in sample_items)
    # Update project total
    cursor.execute("UPDATE project_estimates SET total_cost = ? WHERE id = ?;", (total_cost, estimate_id))

    cursor.executemany("""
    INSERT INTO estimate_items (estimate_id, material_id, supplier_id, quantity, unit, unit_price, total_price, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, sample_items)

    conn.commit()
    conn.close()
    print("Database seeding completed successfully!")

    # Integrate real-world materials, genuine suppliers, and authentic imagery
    try:
        from scripts.import_real_data import import_real_data
        import_real_data()
    except Exception as e:
        print(f"Notice: Real-world data import skipped ({e})")

if __name__ == '__main__':
    seed_database(force=True)
