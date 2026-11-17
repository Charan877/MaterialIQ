"""
MaterialIQ Standard Unit Registry & Dimensional Conversion Engine
Defines standard commercial units, dimensions, and strict validation logic.
Cross-dimensional comparisons (e.g. piece vs sq.ft) are strictly prohibited.
"""

UNITS_REGISTRY = [
    # Area
    {
        "code": "sq.ft",
        "name": "Square Foot",
        "unit_type": "area",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "sq.ft",
        "description": "Standard Indian commercial stone, plywood, and flooring measurement unit."
    },
    {
        "code": "sq.m",
        "name": "Square Meter",
        "unit_type": "area",
        "conversion_factor_to_base": 10.76391,
        "base_unit_code": "sq.ft",
        "description": "Metric area unit (1 sq.m = 10.7639 sq.ft), standard for European tiles and stone exports."
    },
    # Volume
    {
        "code": "liter",
        "name": "Liter",
        "unit_type": "volume",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "liter",
        "description": "Standard liquid volume unit for architectural paints, primers, and coatings."
    },
    {
        "code": "ml",
        "name": "Milliliter",
        "unit_type": "volume",
        "conversion_factor_to_base": 0.001,
        "base_unit_code": "liter",
        "description": "Metric milliliter unit for tinting stains, hardeners, and small chemical packs."
    },
    {
        "code": "cu.m",
        "name": "Cubic Meter",
        "unit_type": "volume",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "cu.m",
        "description": "Standard volumetric measurement for raw timber logs and bulk quarry blocks."
    },
    # Length
    {
        "code": "r.m",
        "name": "Running Meter",
        "unit_type": "length",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "r.m",
        "description": "Linear running meter for architectural profiles, edge banding, and wiring conduits."
    },
    {
        "code": "meter",
        "name": "Meter",
        "unit_type": "length",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "r.m",
        "description": "Standard metric length for fabric rolls, wire reels, and pipes."
    },
    {
        "code": "ft",
        "name": "Foot",
        "unit_type": "length",
        "conversion_factor_to_base": 0.3048,
        "base_unit_code": "r.m",
        "description": "Linear foot unit for moldings, cornices, and timber battens."
    },
    # Weight
    {
        "code": "kg",
        "name": "Kilogram",
        "unit_type": "weight",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "kg",
        "description": "Standard mass measurement for tile adhesives, epoxy grouts, and fasteners."
    },
    {
        "code": "gram",
        "name": "Gram",
        "unit_type": "weight",
        "conversion_factor_to_base": 0.001,
        "base_unit_code": "kg",
        "description": "Metric mass unit for pigment concentrates and specialty additives."
    },
    # Discrete Counts & Packaging
    {
        "code": "piece",
        "name": "Piece",
        "unit_type": "count",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "piece",
        "description": "Individual discrete item count for sanitaryware, faucets, handles, and electrical modules."
    },
    {
        "code": "pair",
        "name": "Pair",
        "unit_type": "count",
        "conversion_factor_to_base": 2.0,
        "base_unit_code": "piece",
        "description": "Set of two matching items, standard for concealed cabinet hinges and drawer slides."
    },
    {
        "code": "set",
        "name": "Set",
        "unit_type": "count",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "set",
        "description": "Assembled multi-component unit (e.g. mortise lock with cylinder, keys, and handles)."
    },
    {
        "code": "sheet",
        "name": "Sheet",
        "unit_type": "packaging",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "sheet",
        "description": "Standard 8x4 ft or 7x4 ft manufactured flat board or laminate panel."
    },
    {
        "code": "slab",
        "name": "Slab",
        "unit_type": "packaging",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "slab",
        "description": "Individual natural stone gangsaw slab or cutter slab sold as an unbroken unit."
    },
    {
        "code": "box",
        "name": "Box",
        "unit_type": "packaging",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "box",
        "description": "Manufacturer packaged carton for ceramic tiles, fasteners, and cabinet components."
    },
    {
        "code": "roll",
        "name": "Roll",
        "unit_type": "packaging",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "roll",
        "description": "Wound continuous coil for architectural wallpaper, edge band tape, and vinyl sheet."
    },
    {
        "code": "bag",
        "name": "Bag",
        "unit_type": "packaging",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "bag",
        "description": "Heavy paper or woven polypropylene sack (e.g. 20kg/30kg tile adhesive or white cement)."
    },
    {
        "code": "pack",
        "name": "Pack",
        "unit_type": "packaging",
        "conversion_factor_to_base": 1.0,
        "base_unit_code": "pack",
        "description": "Standard retail multipack unit for screws, wall plugs, and small hardware accessories."
    }
]

def get_unit_by_code(code):
    """Retrieve unit record by normalized code."""
    c_lower = code.strip().lower()
    for u in UNITS_REGISTRY:
        if u["code"].lower() == c_lower:
            return u
    return None

def is_valid_unit(code):
    """Check if unit code exists in standard registry."""
    return get_unit_by_code(code) is not None

def can_convert_units(source_unit, target_unit):
    """
    Check if two units belong to the same dimension and can be mathematically converted.
    Cross-dimensional conversions (e.g. area to count) strictly return False.
    """
    u1 = get_unit_by_code(source_unit)
    u2 = get_unit_by_code(target_unit)
    if not u1 or not u2:
        return False
    # Must share identical unit_type and base_unit_code
    return u1["unit_type"] == u2["unit_type"] and u1["base_unit_code"] == u2["base_unit_code"]

def convert_quantity(amount, source_unit, target_unit):
    """
    Convert amount from source_unit to target_unit.
    Raises ValueError on cross-dimensional or unrecognized conversion.
    """
    if source_unit == target_unit:
        return amount
    u1 = get_unit_by_code(source_unit)
    u2 = get_unit_by_code(target_unit)
    if not can_convert_units(source_unit, target_unit):
        raise ValueError(
            f"Invalid conversion: Cannot convert '{source_unit}' ({u1['unit_type'] if u1 else 'unknown'}) "
            f"to '{target_unit}' ({u2['unit_type'] if u2 else 'unknown'}). Cross-dimensional comparison is forbidden."
        )
    # Convert source amount to base unit, then from base unit to target unit
    amount_in_base = amount * u1["conversion_factor_to_base"]
    amount_in_target = amount_in_base / u2["conversion_factor_to_base"]
    return amount_in_target

def convert_unit_price(price_per_source_unit, source_unit, target_unit):
    """
    Convert price per unit.
    For example: If 1 sq.m = 10.7639 sq.ft, then price per sq.ft = (price per sq.m) / 10.7639.
    """
    if source_unit == target_unit:
        return price_per_source_unit
    if not can_convert_units(source_unit, target_unit):
        raise ValueError(f"Cannot compare price in '{source_unit}' against '{target_unit}': different physical dimensions.")
    # Calculate how many target units are in 1 source unit
    ratio = convert_quantity(1.0, source_unit, target_unit)
    return price_per_source_unit / ratio
