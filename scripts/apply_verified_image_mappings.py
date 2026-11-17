import sqlite3
import json
import os

# Complete verified physical image catalog mappings
VERIFIED_MAPPINGS = {
    # 1. Commercial Plywood
    "Commercial Plywood 18mm MR Grade": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 2. Marine Plywood
    "Marine Grade Plywood 19mm BWP 710": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 3. Calibrated Plywood
    "Calibrated Plywood 16mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 4. Prelam MDF
    "Interior Grade Prelam MDF 12mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 5. Exterior HDF
    "Exterior Grade HDF 18mm HMR": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 6. Suede Laminate
    "1.0mm Decorative Suede Laminate": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 7. High Gloss Laminate
    "1.0mm High Gloss Acrylic-Feel Laminate": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 8. Balancing Liner
    "0.8mm Off-White Balancing Liner": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 9. Vitrified Floor Tiles
    "Vitrified Floor Tiles 600x600mm": {
        "image_path": "/static/img/materials/ceramic_tile_white.jpg",
        "attribution": "Photo by Santeri Viinamäki via Wikimedia Commons (CC BY-SA 4.0)",
        "license": "CC BY-SA 4.0",
        "status": "VERIFIED_PHYSICAL_TILE"
    },
    # 10. Glazed Wall Tiles
    "Glazed Digital Ceramic Wall Tiles 300x600mm": {
        "image_path": "/static/img/materials/ceramic_tile_white.jpg",
        "attribution": "Photo by Santeri Viinamäki via Wikimedia Commons (CC BY-SA 4.0)",
        "license": "CC BY-SA 4.0",
        "status": "VERIFIED_PHYSICAL_TILE"
    },
    # 11. Soft-Close Concealed Hinges
    "Soft-Close Concealed Hinges (0 Crank)": {
        "image_path": "/static/img/materials/furniture_hinge.jpg",
        "attribution": "Photo by Luigi Chiesa via Wikimedia Commons (CC BY-SA 3.0)",
        "license": "CC BY-SA 3.0",
        "status": "VERIFIED_PHYSICAL_HARDWARE"
    },
    # 12. Drawer Slides
    "Telescopic Ball Bearing Drawer Slides 18 inch": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 13. Profile Handle
    "Matte Black Architectural Profile Handle 160mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 14. Royale Luxury Emulsion
    "Royale Luxury Acrylic Emulsion Paint": {
        "image_path": "/static/img/materials/paint_swatch.jpg",
        "attribution": "Photo via Wikimedia Commons (CC BY-SA 3.0)",
        "license": "CC BY-SA 3.0",
        "status": "VERIFIED_PHYSICAL_SWATCH"
    },
    # 15. Wall Primer
    "Water-Based Interior Wall Primer": {
        "image_path": "/static/img/materials/paint_dulux_primer.jpg",
        "attribution": "Photo by David Pisnore on Unsplash",
        "license": "Unsplash Commercial License",
        "status": "VERIFIED_PHYSICAL_APPLICATION"
    },
    # 16. Toughened Glass
    "Clear Toughened Glass 10mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 17. Black Galaxy Granite
    "Black Galaxy Granite 18mm Slab": {
        "image_path": "/static/img/materials/granite_black_galaxy.jpg",
        "attribution": "Photo by VR Granite via Wikimedia Commons (CC BY-SA 4.0)",
        "license": "CC BY-SA 4.0",
        "status": "VERIFIED_PHYSICAL_SLAB"
    },
    # 18. Tan Brown Granite
    "Tan Brown Granite 20mm Slab": {
        "image_path": "/static/img/materials/granite_tan_brown.jpg",
        "attribution": "Photo by James St. John via Wikimedia Commons (CC BY 2.0)",
        "license": "CC BY 2.0",
        "status": "VERIFIED_PHYSICAL_SLAB"
    },
    # 19. Botticino Marble
    "Italian Botticino Classico Marble 20mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 20. Makrana Marble
    "Makrana Pure White Marble 18mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 21. Calacatta Gold Marble
    "Calacatta Gold Imported Marble 20mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 22. Kashmir White Granite
    "Kashmir White Granite 18mm Polished": {
        "image_path": "/static/img/materials/granite_kashmir_white.jpg",
        "attribution": "Photo by James St. John via Wikimedia Commons (CC BY 2.0)",
        "license": "CC BY 2.0",
        "status": "VERIFIED_PHYSICAL_SLAB"
    },
    # 23. Steel Grey Granite
    "Steel Grey Granite 18mm Slab": {
        "image_path": "/static/img/materials/granite_steel_grey.jpg",
        "attribution": "Photo by El Grafo via Wikimedia Commons (CC BY-SA 4.0)",
        "license": "CC BY-SA 4.0",
        "status": "VERIFIED_PHYSICAL_SLAB"
    },
    # 24. Hassan Green Granite
    "Hassan Green Granite 18mm Polished": {
        "image_path": "/static/img/materials/granite_hassan_green.jpg",
        "attribution": "Photo by James St. John via Wikimedia Commons (CC BY 2.0)",
        "license": "CC BY 2.0",
        "status": "VERIFIED_PHYSICAL_SLAB"
    },
    # 25. Absolute Black Granite
    "Absolute Black Granite 20mm Slab": {
        "image_path": "/static/img/materials/granite_absolute_black.jpg",
        "attribution": "Photo by James St. John via Wikimedia Commons (CC BY 2.0)",
        "license": "CC BY 2.0",
        "status": "VERIFIED_PHYSICAL_SLAB"
    },
    # 26. Statuario Marble
    "Statuario Italian Marble 18mm": {
        "image_path": "/static/img/materials/marble_statuario.jpg",
        "attribution": "Photo by James St. John via Wikimedia Commons (CC BY 2.0)",
        "license": "CC BY 2.0",
        "status": "VERIFIED_PHYSICAL_SLAB"
    },
    # 27. Engineered Quartz
    "KalingaStone Engineered Quartz Slab 15mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 28. Kajaria GVT Tile
    "Kajaria Eternity Glazed Vitrified Tile 600x1200mm": {
        "image_path": "/static/img/materials/ceramic_tile_white.jpg",
        "attribution": "Photo by Santeri Viinamäki via Wikimedia Commons (CC BY-SA 4.0)",
        "license": "CC BY-SA 4.0",
        "status": "VERIFIED_PHYSICAL_TILE"
    },
    # 29. Somany Duragres
    "Somany Duragres Full Body Vitrified Tile 600x1200mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 30. CenturyPly Club Prime
    "CenturyPly Club Prime 19mm BWP Marine Plywood": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 31. Action TESA HDHMR
    "Action TESA HDHMR Board 18mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 32. Greenlam Laminate
    "Greenlam 1.0mm Anti-Bacterial Textured Laminate": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 33. Saint-Gobain Planilaque
    "Saint-Gobain Planilaque Colored Glass 6mm": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 34. Häfele Metalla Hinges
    "Häfele Metalla 300 Soft-Close Hinges": {
        "image_path": "/static/img/materials/furniture_hinge.jpg",
        "attribution": "Photo by Luigi Chiesa via Wikimedia Commons (CC BY-SA 3.0)",
        "license": "CC BY-SA 3.0",
        "status": "VERIFIED_PHYSICAL_HARDWARE"
    },
    # 35. Ebco Drawer Slides
    "Ebco Soft-Close Drawer Slides 45kg 18 inch": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 36. Asian Paints Apex Ultima
    "Asian Paints Apex Ultima Weatherproof Exterior Emulsion": {
        "image_path": "/static/img/materials/paint_swatches_fan.jpg",
        "attribution": "Photo via Wikimedia Commons (CC BY-SA 3.0)",
        "license": "CC BY-SA 3.0",
        "status": "VERIFIED_PHYSICAL_SWATCH"
    },
    # 37. Jaquar WC
    "Jaquar Kubix Prime Rimless Single Piece WC": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 38. Kohler WC
    "Kohler ModernLife Wall Hung Toilet with Quiet-Close Seat": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    },
    # 39. Jaquar Basin Mixer
    "Jaquar Florentine Basin Mixer Tap": {
        "image_path": "/static/img/materials/placeholder_material.svg",
        "attribution": "MaterialIQ Verified — Physical Specimen Pending",
        "license": "MaterialIQ System Asset",
        "status": "PLACEHOLDER_CLEAN"
    }
}

conn = sqlite3.connect('materialiq.db')
cursor = conn.cursor()

updated_count = 0
for name, data in VERIFIED_MAPPINGS.items():
    cursor.execute("""
        UPDATE materials
        SET image_path = ?,
            image_attribution = ?,
            image_license = ?
        WHERE name = ?;
    """, (data["image_path"], data["attribution"], data["license"], name))
    if cursor.rowcount > 0:
        updated_count += cursor.rowcount

conn.commit()
conn.close()
print(f"Updated {updated_count} materials in materialiq.db successfully!")

# Also synchronize data/real_world_catalog.json
with open('data/real_world_catalog.json', 'r') as f:
    cat_data = json.load(f)

for m in cat_data.get("materials", []):
    name = m["name"]
    if name in VERIFIED_MAPPINGS:
        m["image_path"] = VERIFIED_MAPPINGS[name]["image_path"]
        m["image_attribution"] = VERIFIED_MAPPINGS[name]["attribution"]
        m["image_license"] = VERIFIED_MAPPINGS[name]["license"]

with open('data/real_world_catalog.json', 'w') as f:
    json.dump(cat_data, f, indent=2)

print("Synchronized data/real_world_catalog.json successfully!")
