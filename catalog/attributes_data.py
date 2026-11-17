"""
MaterialIQ Category Attribute Definitions
Provides reusable, typed technical specification schemas for architectural material categories.
"""

CATEGORY_ATTRIBUTES = {
    # 1. Natural Stone & Granite / Marble
    "natural-stone": [
        {"attribute_code": "thickness_mm", "attribute_name": "Slab Thickness", "data_type": "number", "unit_code": "mm", "is_required": 1, "description": "Nominal slab thickness in millimeters (e.g. 18, 20, 30)."},
        {"attribute_code": "dimensions_approx", "attribute_name": "Slab Dimensions (Approx)", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Typical gangsaw or cutter slab size (e.g. 10x6 ft, 8x3 ft)."},
        {"attribute_code": "surface_finish", "attribute_name": "Surface Finish", "data_type": "select", "options_json": '["Mirror Polished", "Honed", "Flamed", "Leather / River Wash", "Bush-Hammered", "Antique / Lapato", "Sawn Raw"]', "is_required": 1, "description": "Factory or processing yard surface treatment."},
        {"attribute_code": "color_family", "attribute_name": "Color Family", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Dominant natural mineral coloration (e.g. Deep Black, Pure White, Forest Green)."},
        {"attribute_code": "quarry_origin", "attribute_name": "Quarry / Geological Origin", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Country, state, or quarry district of origin (e.g. Andhra Pradesh, Carrara Italy)."},
        {"attribute_code": "commercial_grade", "attribute_name": "Commercial Grade", "data_type": "select", "options_json": '["First Choice / Export Grade", "Commercial Standard", "Economy / Line Grade"]', "is_required": 0, "description": "Batch grading classification based on structural integrity and pattern consistency."},
        {"attribute_code": "batch_lot_number", "attribute_name": "Slab Lot / Block Identification", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Quarry block identification or gangsaw bundle lot tracking number."}
    ],

    # 2. Engineered Stone
    "engineered-stone": [
        {"attribute_code": "thickness_mm", "attribute_name": "Slab Thickness", "data_type": "number", "unit_code": "mm", "is_required": 1, "description": "Slab thickness in millimeters (e.g. 15, 20, 30)."},
        {"attribute_code": "sheet_size", "attribute_name": "Standard Sheet Size", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Jumbo or standard slab dimensions (e.g. 3100x1400mm)."},
        {"attribute_code": "quartz_content_pct", "attribute_name": "Quartz / Mineral Content (%)", "data_type": "number", "unit_code": "%", "is_required": 0, "description": "Percentage of natural crystalline quartz filler."},
        {"attribute_code": "surface_finish", "attribute_name": "Surface Finish", "data_type": "select", "options_json": '["Polished", "Suede / Honed", "Volcano / Textured"]', "is_required": 1, "description": "Engineered factory finish texture."}
    ],

    # 3. Tiles and Flooring
    "tiles-and-flooring": [
        {"attribute_code": "tile_size_mm", "attribute_name": "Tile Format / Size", "data_type": "string", "unit_code": "mm", "is_required": 1, "description": "Nominal dimensions (e.g. 600x600mm, 600x1200mm, 800x1600mm)."},
        {"attribute_code": "thickness_mm", "attribute_name": "Thickness", "data_type": "number", "unit_code": "mm", "is_required": 0, "description": "Body thickness in millimeters (e.g. 9.0, 10.5)."},
        {"attribute_code": "body_type", "attribute_name": "Body Composition", "data_type": "select", "options_json": '["Glazed Vitrified (GVT)", "Polished Glazed Vitrified (PGVT)", "Full Body Vitrified", "Double Charged", "Ceramic"]', "is_required": 1, "description": "Manufacturing body technology."},
        {"attribute_code": "surface_finish", "attribute_name": "Surface Finish", "data_type": "select", "options_json": '["High Gloss / Nano Polished", "Matt / Anti-Skid", "Satin / Carving", "Sugar / Punch Texture", "Rustic"]', "is_required": 1, "description": "Glaze texture and optical reflection."},
        {"attribute_code": "water_absorption_pct", "attribute_name": "Water Absorption Classification", "data_type": "string", "unit_code": "%", "is_required": 0, "description": "Water absorption percentage (e.g. Group BIa <0.5%, Group BIIa 3-6%)."},
        {"attribute_code": "pieces_per_box", "attribute_name": "Pieces Per Box", "data_type": "number", "unit_code": "piece", "is_required": 0, "description": "Standard packaged carton count."},
        {"attribute_code": "coverage_per_box_sqft", "attribute_name": "Coverage Per Box (sq.ft)", "data_type": "number", "unit_code": "sq.ft", "is_required": 0, "description": "Surface area coverage provided per packed box."}
    ],

    # 5. Plywood and Boards
    "plywood-and-boards": [
        {"attribute_code": "ply_grade", "attribute_name": "Standard Grade", "data_type": "select", "options_json": '["IS 710 BWP Marine", "IS 303 BWR", "IS 303 MR Commercial", "E1 Prelam MDF", "HDHMR Green", "HMR HDF"]', "is_required": 1, "description": "BIS or manufacturer performance classification."},
        {"attribute_code": "thickness_mm", "attribute_name": "Board Thickness", "data_type": "number", "unit_code": "mm", "is_required": 1, "description": "Nominal board thickness (e.g. 6, 9, 12, 16, 18, 19, 25)."},
        {"attribute_code": "sheet_dimension", "attribute_name": "Sheet Dimensions", "data_type": "string", "unit_code": "ft", "is_required": 1, "description": "Panel sizing (e.g. 8x4 ft, 7x4 ft, 7x3 ft)."},
        {"attribute_code": "core_timber_species", "attribute_name": "Core Timber Composition", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Core species (e.g. 100% Gurjan / Eucalyptus / Poplar / Mixed Hardwood)."},
        {"attribute_code": "calibration_status", "attribute_name": "Calibration Type", "data_type": "select", "options_json": '["4-Head Calibrated (Smooth)", "Standard Sanded", "Uncalibrated"]', "is_required": 0, "description": "Surface thickness tolerance sanding level."},
        {"attribute_code": "emission_rating", "attribute_name": "Formaldehyde Emission Grade", "data_type": "select", "options_json": '["E0 (Ultra-Low)", "E1 (Standard Safe)", "E2"]', "is_required": 0, "description": "Indoor air quality emission safety rating."},
        {"attribute_code": "applicable_standard", "attribute_name": "Applicable BIS Standard", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Official certification standard (e.g. IS 710, IS 303, IS 12406)."}
    ],

    # 6. Laminates and Decorative Surfaces
    "laminates-and-surfaces": [
        {"attribute_code": "thickness_mm", "attribute_name": "Laminate Thickness", "data_type": "number", "unit_code": "mm", "is_required": 1, "description": "Sheet thickness (e.g. 0.8, 1.0, 1.25, 1.5)."},
        {"attribute_code": "sheet_size", "attribute_name": "Sheet Size", "data_type": "string", "unit_code": "ft", "is_required": 1, "description": "Panel dimension (typically 8x4 ft)."},
        {"attribute_code": "surface_texture", "attribute_name": "Surface Texture Finish", "data_type": "string", "unit_code": None, "is_required": 1, "description": "Finish aesthetic (e.g. Suede, High Gloss, Veneer Woodgrain, Leather, Chalk)."},
        {"attribute_code": "anti_bacterial", "attribute_name": "Anti-Bacterial Coating", "data_type": "boolean", "unit_code": None, "is_required": 0, "description": "Presence of active silver-ion antimicrobial surface layer."}
    ],

    # 8. Glass and Mirrors
    "glass-and-mirrors": [
        {"attribute_code": "glass_type", "attribute_name": "Glass Type", "data_type": "select", "options_json": '["Clear Float", "Toughened Safety Glass", "Laminated Glass", "Insulated (DGU)", "Lacquered / Back-Painted", "Reeded / Fluted", "Frosted / Acid-Etched", "Silver Mirror"]', "is_required": 1, "description": "Processing method and glass construction."},
        {"attribute_code": "thickness_mm", "attribute_name": "Glass Thickness", "data_type": "number", "unit_code": "mm", "is_required": 1, "description": "Nominal pane thickness (e.g. 4, 5, 6, 8, 10, 12, 15)."},
        {"attribute_code": "optical_transparency", "attribute_name": "Transparency / Tint", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Optical characteristics (e.g. Extra Clear Low-Iron, Standard Float, Bronze Tint, Opaque)."},
        {"attribute_code": "edge_processing", "attribute_name": "Edge Treatment", "data_type": "select", "options_json": '["Pencil Polished", "Flat Polished with Arris", "Beveled Edge", "Raw Cut"]', "is_required": 0, "description": "Finished perimeter edge grinding specification."}
    ],

    # 9. Architectural Hardware
    "architectural-hardware": [
        {"attribute_code": "hardware_category", "attribute_name": "Mechanism Type", "data_type": "select", "options_json": '["Concealed Hinge", "Drawer Runner", "Cabinet Handle", "Mortise Lock", "Door Closer", "Architectural Profile"]', "is_required": 1, "description": "Functional mechanism classification."},
        {"attribute_code": "opening_angle_deg", "attribute_name": "Opening Angle", "data_type": "number", "unit_code": "deg", "is_required": 0, "description": "Hinge door opening rotation angle (e.g. 95, 105, 110, 165)."},
        {"attribute_code": "load_capacity_kg", "attribute_name": "Rated Load Capacity", "data_type": "number", "unit_code": "kg", "is_required": 0, "description": "Maximum tested dynamic weight rating (e.g. 30, 45, 60)."},
        {"attribute_code": "primary_material", "attribute_name": "Primary Material", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Substrate metal (e.g. Cold-Rolled Steel, Zinc Alloy, Solid Brass, Aluminum Extrusion)."},
        {"attribute_code": "surface_finish", "attribute_name": "Finish / Color", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Exterior coating (e.g. Nickel Plated, Anodized Matte Black, PVD Rose Gold, Stainless Steel Brushed)."},
        {"attribute_code": "soft_close_integrated", "attribute_name": "Integrated Damping / Soft-Close", "data_type": "boolean", "unit_code": None, "is_required": 0, "description": "Whether hydraulic silent closing damping is built into the mechanism."}
    ],

    # 11. Sanitaryware
    "sanitaryware": [
        {"attribute_code": "mounting_type", "attribute_name": "Mounting Type", "data_type": "select", "options_json": '["Floor-Mounted One-Piece", "Wall-Hung with Concealed Cistern", "Tabletop / Countertop", "Under-Counter", "Semi-Recessed"]', "is_required": 1, "description": "Installation mounting design."},
        {"attribute_code": "flushing_system", "attribute_name": "Flushing Mechanism", "data_type": "select", "options_json": '["Rimless Washdown", "Siphonic Vortex", "Dual Flush 3/6 L", "Tornado Clean"]', "is_required": 0, "description": "Internal hydraulic bowl wash mechanism."},
        {"attribute_code": "trap_distance_mm", "attribute_name": "Rough-In / Trap Distance", "data_type": "number", "unit_code": "mm", "is_required": 0, "description": "S-trap floor distance (e.g. 220mm, 300mm) or P-trap wall height."},
        {"attribute_code": "seat_cover_type", "attribute_name": "Seat Cover Specification", "data_type": "string", "unit_code": None, "is_required": 0, "description": "UF Duroplast soft-closing quick-release detachable seat cover specification."}
    ],

    # 12. Bath Fittings
    "bath-fittings": [
        {"attribute_code": "body_material", "attribute_name": "Body Material", "data_type": "string", "unit_code": None, "is_required": 1, "description": "Core metallurgy (e.g. Solid High-Copper Brass Ingot)."},
        {"attribute_code": "cartridge_type", "attribute_name": "Cartridge Specification", "data_type": "string", "unit_code": None, "is_required": 0, "description": "Internal valve mechanism (e.g. 35mm Ceramic Disc Cartridge tested to 500k cycles)."},
        {"attribute_code": "finish_coating", "attribute_name": "Finish Coating", "data_type": "string", "unit_code": None, "is_required": 1, "description": "Coating technology (e.g. Multi-layer Chrome, PVD Brushed Gold, Matte Black Powder Coated)."},
        {"attribute_code": "operating_pressure_bar", "attribute_name": "Recommended Operating Pressure", "data_type": "string", "unit_code": "bar", "is_required": 0, "description": "Working pressure range (e.g. 1.0 - 5.0 bar)."}
    ],

    # 13. Paints and Coatings
    "paints-and-coatings": [
        {"attribute_code": "coating_type", "attribute_name": "Product Chemistry", "data_type": "select", "options_json": '["100% Acrylic Emulsion", "Water-Based Primer", "Polyurethane (PU) 2K", "Solvent Thinned Enamel", "Silicone Exterior Emulsion"]', "is_required": 1, "description": "Base resin chemistry."},
        {"attribute_code": "sheen_level", "attribute_name": "Sheen / Luster", "data_type": "select", "options_json": '["Dead Matt", "Eggshell / Rich Matt", "Soft Sheen", "Semi-Gloss", "High Gloss"]', "is_required": 1, "description": "Light reflection level of cured film."},
        {"attribute_code": "pack_sizes_available", "attribute_name": "Pack Sizes", "data_type": "string", "unit_code": "liter", "is_required": 0, "description": "Standard container capacities (e.g. 1L, 4L, 10L, 20L)."},
        {"attribute_code": "theoretical_coverage_sqft_per_l", "attribute_name": "Coverage Per Coat", "data_type": "number", "unit_code": "sq.ft/liter", "is_required": 0, "description": "Theoretical spreading rate on smooth non-porous plaster."},
        {"attribute_code": "dilution_ratio_pct", "attribute_name": "Recommended Water Dilution", "data_type": "string", "unit_code": "%", "is_required": 0, "description": "Recommended potable water dilution percentage by volume."}
    ]
}
