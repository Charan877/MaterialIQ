"""
MaterialIQ Master Catalogue - Import Template Generator
Generates standard CSV and JSON templates with schema instructions and realistic architectural sample rows.
"""

import os
import csv
import json

TEMPLATE_ROWS = [
    {
        "product_name": "Absolute Black Granite 20mm Polished Slab",
        "category": "Granite",
        "brand": "",
        "material_family": "Absolute Black Granite",
        "sku": "IMP-GRN-AB-001",
        "variant_sku": "IMP-GRN-AB-001-20MM",
        "variant_name": "20mm Mirror Polished Gangsaw Slab",
        "dimensions": "10 x 6 ft slab",
        "thickness": "20mm",
        "finish": "Mirror Polished",
        "grade": "First Choice",
        "color": "Deep Pitch Black",
        "unit": "sq.ft",
        "image_path": "/static/img/materials/granite_absolute_black.jpg",
        "image_license": "CC BY 2.0",
        "image_attribution": "Photo by James St. John via Wikimedia Commons",
        "image_type": "exact_product",
        "data_origin": "real",
        "source_url": "https://srikalabhyraveshwaragranites.com",
        "description": "High-density natural dolerite granite with fine crystalline grain for premium kitchen countertops."
    },
    {
        "product_name": "CenturyPly Club Prime BWP Marine Plywood",
        "category": "Plywood and Boards",
        "brand": "CenturyPly",
        "material_family": "",
        "sku": "IMP-PLY-CP-001",
        "variant_sku": "IMP-PLY-CP-001-19MM",
        "variant_name": "19mm BWP Grade 8x4 ft",
        "dimensions": "8 x 4 ft sheet",
        "thickness": "19mm",
        "finish": "Calibrated Raw",
        "grade": "IS 710 Marine",
        "color": "Natural Wood",
        "unit": "sq.ft",
        "image_path": "/static/img/materials/placeholder_material.svg",
        "image_license": "MaterialIQ System Asset",
        "image_attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "image_type": "placeholder",
        "data_origin": "real",
        "source_url": "https://centuryply.com",
        "description": "Boiling Water Proof marine grade plywood with GLP technology for modular kitchen carcasses."
    },
    {
        "product_name": "Kajaria Eternity Glazed Vitrified Tile 600x1200mm",
        "category": "Tiles and Flooring",
        "brand": "Kajaria",
        "material_family": "",
        "sku": "IMP-TLE-KJ-001",
        "variant_sku": "IMP-TLE-KJ-001-60120",
        "variant_name": "600x1200mm Statuario Polished GVT",
        "dimensions": "600 x 1200 mm",
        "thickness": "9mm",
        "finish": "High Gloss / Nano Polished",
        "grade": "Premium Export",
        "color": "Statuario White",
        "unit": "sq.ft",
        "image_path": "/static/img/materials/ceramic_tile_white.jpg",
        "image_license": "CC BY-SA 4.0",
        "image_attribution": "Photo by Santeri Viinamäki via Wikimedia Commons",
        "image_type": "verified_specimen",
        "data_origin": "real",
        "source_url": "https://kajariaceramics.com",
        "description": "Large format glazed vitrified tile reproducing natural Italian marble for living room flooring."
    },
    {
        "product_name": "Hettich Sensys 8645i Soft-Close Concealed Hinge",
        "category": "Architectural Hardware",
        "brand": "Hettich",
        "material_family": "",
        "sku": "IMP-HDW-HT-001",
        "variant_sku": "IMP-HDW-HT-001-0CRK",
        "variant_name": "0 Crank Full Overlay with Silent System",
        "dimensions": "35mm cup diameter",
        "thickness": "110 deg opening",
        "finish": "Nickel Plated",
        "grade": "Commercial Heavy-Duty",
        "color": "Metallic Silver",
        "unit": "pair",
        "image_path": "/static/img/materials/furniture_hinge.jpg",
        "image_license": "CC BY-SA 3.0",
        "image_attribution": "Photo by Luigi Chiesa via Wikimedia Commons",
        "image_type": "exact_product",
        "data_origin": "real",
        "source_url": "https://hettich.com/in",
        "description": "Concealed furniture hinge with integrated soft-close damping and toolless clip-on assembly."
    }
]

def generate_templates(target_dir="data/templates"):
    """Generate both CSV and JSON template files for bulk catalogue imports."""
    os.makedirs(target_dir, exist_ok=True)
    
    csv_path = os.path.join(target_dir, "catalog_import_template.csv")
    fieldnames = list(TEMPLATE_ROWS[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(TEMPLATE_ROWS)

    json_path = os.path.join(target_dir, "catalog_import_template.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"schema_version": "1.0", "products": TEMPLATE_ROWS}, f, indent=2)

    return {"csv_path": csv_path, "json_path": json_path}

if __name__ == '__main__':
    res = generate_templates()
    print("Generated templates at:", res)
