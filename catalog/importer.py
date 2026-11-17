"""
MaterialIQ Master Catalogue - Bulk Import Engine
Supports CSV and JSON batch catalog imports with comprehensive schema validation,
dry-run preview, row-level error reporting, duplicate detection, and atomic rollback.
"""

import sqlite3
import csv
import json
import os
import re
from datetime import datetime
from config import Config
from catalog.units_data import is_valid_unit

class CatalogImporter:
    def __init__(self, db_path=None):
        self.db_path = db_path or Config.DATABASE_PATH

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _load_lookups(self, cursor):
        """Preload lookup caches for high-performance batch validation."""
        cursor.execute("SELECT id, slug, name, parent_id FROM categories WHERE is_active = 1;")
        cats = cursor.fetchall()
        cat_by_slug = {c["slug"]: c["id"] for c in cats}
        cat_by_name = {c["name"].lower().strip(): c["id"] for c in cats}

        cursor.execute("SELECT id, slug, name FROM brands WHERE is_active = 1;")
        brands = cursor.fetchall()
        brand_by_slug = {b["slug"]: b["id"] for b in brands}
        brand_by_name = {b["name"].lower().strip(): b["id"] for b in brands}

        cursor.execute("SELECT id, code, name FROM units WHERE is_active = 1;")
        units = cursor.fetchall()
        unit_by_code = {u["code"].lower().strip(): u["id"] for u in units}

        cursor.execute("SELECT id, slug, name FROM material_families WHERE is_active = 1;")
        families = cursor.fetchall()
        family_by_slug = {f["slug"]: f["id"] for f in families}
        family_by_name = {f["name"].lower().strip(): f["id"] for f in families}

        cursor.execute("SELECT sku FROM products WHERE sku IS NOT NULL;")
        existing_product_skus = {row["sku"].strip().lower() for row in cursor.fetchall()}

        cursor.execute("SELECT sku FROM product_variants WHERE sku IS NOT NULL;")
        existing_variant_skus = {row["sku"].strip().lower() for row in cursor.fetchall()}

        # Existing product duplicate keys: (brand_id, category_id, normalized_name)
        cursor.execute("SELECT id, brand_id, category_id, LOWER(TRIM(name)) as norm_name FROM products;")
        existing_products_keys = {(p["brand_id"], p["category_id"], p["norm_name"]): p["id"] for p in cursor.fetchall()}

        return {
            "cat_by_slug": cat_by_slug,
            "cat_by_name": cat_by_name,
            "brand_by_slug": brand_by_slug,
            "brand_by_name": brand_by_name,
            "unit_by_code": unit_by_code,
            "family_by_slug": family_by_slug,
            "family_by_name": family_by_name,
            "existing_product_skus": existing_product_skus,
            "existing_variant_skus": existing_variant_skus,
            "existing_products_keys": existing_products_keys
        }

    def validate_row(self, row, lookups, row_index):
        """
        Validate a single row dictionary against the master catalog schema rules.
        Returns (is_valid, errors, resolved_data).
        """
        errors = []
        resolved = {}

        # 1. Product Name (Required)
        name = (row.get("product_name") or row.get("name") or "").strip()
        if not name:
            errors.append("Product name is required and cannot be empty.")
        resolved["name"] = name

        # 2. Category / Subcategory (Required)
        cat_input = (row.get("category") or row.get("category_slug") or "").strip()
        if not cat_input:
            errors.append("Category or category_slug is required.")
            resolved["category_id"] = None
        else:
            cat_id = lookups["cat_by_slug"].get(cat_input.lower()) or lookups["cat_by_name"].get(cat_input.lower())
            if not cat_id:
                errors.append(f"Unrecognized category '{cat_input}'. Must match an active master category or subcategory.")
                resolved["category_id"] = None
            else:
                resolved["category_id"] = cat_id

        # 3. Brand (Optional, but must exist if provided)
        brand_input = (row.get("brand") or row.get("brand_name") or "").strip()
        if brand_input:
            brand_id = lookups["brand_by_slug"].get(brand_input.lower()) or lookups["brand_by_name"].get(brand_input.lower())
            if not brand_id:
                errors.append(f"Brand '{brand_input}' does not exist in master brands registry. Please register brand first.")
                resolved["brand_id"] = None
            else:
                resolved["brand_id"] = brand_id
        else:
            resolved["brand_id"] = None

        # 4. Material Family (Optional)
        fam_input = (row.get("material_family") or "").strip()
        if fam_input:
            fam_id = lookups["family_by_slug"].get(fam_input.lower()) or lookups["family_by_name"].get(fam_input.lower())
            resolved["material_family_id"] = fam_id
        else:
            resolved["material_family_id"] = None

        # 5. Standard Unit (Required)
        unit_input = (row.get("unit") or row.get("unit_code") or "").strip().lower()
        if not unit_input:
            errors.append("Standard measurement unit is required.")
            resolved["unit_id"] = None
        elif not is_valid_unit(unit_input):
            errors.append(f"Invalid commercial unit '{unit_input}'. Must match standard unit registry (e.g. sq.ft, sheet, piece, pair).")
            resolved["unit_id"] = None
        else:
            resolved["unit_id"] = lookups["unit_by_code"].get(unit_input)

        # 6. SKU and Duplicate Check
        sku = (row.get("sku") or row.get("model_number") or "").strip()
        if sku and sku.lower() in lookups["existing_product_skus"]:
            errors.append(f"Duplicate product SKU '{sku}' already exists in database.")
        resolved["sku"] = sku or None

        var_sku = (row.get("variant_sku") or "").strip()
        if var_sku and var_sku.lower() in lookups["existing_variant_skus"]:
            errors.append(f"Duplicate variant SKU '{var_sku}' already exists in database.")
        resolved["variant_sku"] = var_sku or None

        # Check multi-column duplicate: Brand + Category + Name
        if name and resolved.get("category_id"):
            dup_key = (resolved["brand_id"], resolved["category_id"], name.lower())
            if dup_key in lookups["existing_products_keys"]:
                errors.append(f"Duplicate product: '{name}' already exists in this brand and category.")

        # 7. Image Path and Licensing Validation
        image_path = (row.get("image_path") or "").strip()
        image_license = (row.get("image_license") or row.get("license_type") or "").strip()
        if image_path:
            # Check if local file exists (if relative to static)
            if image_path.startswith("/static/"):
                local_fs = image_path.lstrip("/")
                if not os.path.exists(local_fs):
                    errors.append(f"Referenced image file does not exist on disk: '{image_path}'")
            if not image_license:
                errors.append(f"Image '{image_path}' provided without mandatory copyright/license declaration.")
        resolved["image_path"] = image_path or None
        resolved["image_license"] = image_license or None
        resolved["image_attribution"] = (row.get("image_attribution") or "").strip() or None
        resolved["image_type"] = (row.get("image_type") or "exact_product").strip().lower()
        if resolved["image_type"] not in ("exact_product", "verified_specimen", "category_representative", "installed_context", "placeholder"):
            resolved["image_type"] = "exact_product"

        # 8. Data Origin & Provenance
        origin = (row.get("data_origin") or "real").strip().lower()
        if origin not in ("real", "sample", "partner"):
            errors.append(f"Invalid data_origin '{origin}'. Allowed values: real, sample, partner.")
        resolved["data_origin"] = origin
        resolved["source_url"] = (row.get("source_url") or "").strip() or None

        # 9. Variant Specifications
        resolved["variant_name"] = (row.get("variant_name") or f"{name} Standard").strip()
        resolved["dimensions"] = (row.get("dimensions") or "").strip() or None
        resolved["thickness"] = (row.get("thickness") or "").strip() or None
        resolved["finish"] = (row.get("finish") or "").strip() or None
        resolved["grade"] = (row.get("grade") or "").strip() or None
        resolved["color"] = (row.get("color") or "").strip() or None
        resolved["description"] = (row.get("description") or "").strip() or None

        is_valid = len(errors) == 0
        return is_valid, errors, resolved

    def import_from_file(self, file_path, dry_run=True, strict=True):
        """
        Execute catalog import from CSV or JSON file.
        - dry_run=True: performs complete validation without inserting products.
        - strict=True: rolls back entire transaction if any row has validation errors.
        """
        if not os.path.exists(file_path):
            return {"success": False, "error": f"File not found: {file_path}"}

        file_ext = os.path.splitext(file_path)[1].lower().lstrip(".")
        if file_ext not in ("csv", "json"):
            return {"success": False, "error": f"Unsupported file format '{file_ext}'. Must be CSV or JSON."}

        # Parse records
        rows = []
        if file_ext == "csv":
            with open(file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
        else:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    rows = data
                elif isinstance(data, dict) and "products" in data:
                    rows = data["products"]
                else:
                    return {"success": False, "error": "Invalid JSON structure. Must be a list of products or contain a 'products' key."}

        batch_number = f"BATCH-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            lookups = self._load_lookups(cursor)

            cursor.execute("""
                INSERT INTO catalog_import_batches (
                    batch_number, filename, file_type, total_rows,
                    valid_rows, invalid_rows, status, dry_run
                ) VALUES (?, ?, ?, ?, 0, 0, 'validating', ?);
            """, (batch_number, os.path.basename(file_path), file_ext, len(rows), 1 if dry_run else 0))
            batch_id = cursor.lastrowid

            validated_rows = []
            valid_count = 0
            invalid_count = 0

            for idx, r in enumerate(rows, start=1):
                is_valid, errors, resolved = self.validate_row(r, lookups, idx)
                if is_valid:
                    valid_count += 1
                    # Avoid duplicate within the same batch
                    if resolved.get("name") and resolved.get("category_id"):
                        batch_dup_key = (resolved["brand_id"], resolved["category_id"], resolved["name"].lower())
                        lookups["existing_products_keys"][batch_dup_key] = -1
                    if resolved.get("sku"):
                        lookups["existing_product_skus"].add(resolved["sku"].lower())
                else:
                    invalid_count += 1

                validated_rows.append({
                    "row_number": idx,
                    "is_valid": is_valid,
                    "errors": errors,
                    "resolved": resolved,
                    "raw": r
                })

            # Check if strict mode blocks insertion
            can_commit = (invalid_count == 0 or not strict) and not dry_run

            created_products = 0
            created_variants = 0

            if can_commit:
                for v in validated_rows:
                    if not v["is_valid"]:
                        cursor.execute("""
                            INSERT INTO catalog_import_rows (
                                batch_id, row_number, raw_data_json,
                                validation_errors_json, status
                            ) VALUES (?, ?, ?, ?, 'error');
                        """, (batch_id, v["row_number"], json.dumps(v["raw"]), json.dumps(v["errors"])))
                        continue

                    res = v["resolved"]
                    p_slug = re.sub(r'[\s_]+', '-', res["name"].lower().strip())
                    p_slug = re.sub(r'[^\w\-]+', '', p_slug) + f"-{idx}"

                    # Insert Product
                    cursor.execute("""
                        INSERT INTO products (
                            name, slug, brand_id, category_id, material_family_id,
                            model_number, sku, description, publication_status,
                            data_origin, source_url, is_active
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Published', ?, ?, 1);
                    """, (
                        res["name"], p_slug, res["brand_id"], res["category_id"],
                        res["material_family_id"], res["sku"], res["sku"],
                        res["description"], res["data_origin"], res["source_url"]
                    ))
                    p_id = cursor.lastrowid
                    created_products += 1

                    # Insert Variant
                    cursor.execute("""
                        INSERT INTO product_variants (
                            product_id, variant_name, sku, dimensions,
                            thickness, finish, grade, color, unit_id, is_default, is_active
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1);
                    """, (
                        p_id, res["variant_name"], res["variant_sku"],
                        res["dimensions"], res["thickness"], res["finish"],
                        res["grade"], res["color"], res["unit_id"]
                    ))
                    var_id = cursor.lastrowid
                    created_variants += 1

                    # Insert Image if provided
                    if res["image_path"]:
                        cursor.execute("""
                            INSERT INTO product_images (
                                product_id, variant_id, image_path,
                                license_type, attribution, image_type,
                                is_primary, sort_order, verification_status, alt_text
                            ) VALUES (?, ?, ?, ?, ?, ?, 1, 0, 'Verified', ?);
                        """, (
                            p_id, var_id, res["image_path"],
                            res["image_license"], res["image_attribution"],
                            res["image_type"], res["name"]
                        ))

                    # Record import row log
                    cursor.execute("""
                        INSERT INTO catalog_import_rows (
                            batch_id, row_number, raw_data_json,
                            validation_errors_json, status, created_product_id, created_variant_id
                        ) VALUES (?, ?, ?, NULL, 'imported', ?, ?);
                    """, (batch_id, v["row_number"], json.dumps(v["raw"]), p_id, var_id))

                # Update batch summary
                batch_status = "completed" if invalid_count == 0 else "completed_with_errors"
                cursor.execute("""
                    UPDATE catalog_import_batches
                    SET valid_rows = ?, invalid_rows = ?, status = ?,
                        log_summary = ?
                    WHERE id = ?;
                """, (
                    valid_count, invalid_count, batch_status,
                    f"Imported {created_products} products and {created_variants} variants.",
                    batch_id
                ))
                conn.commit()

            else:
                # Dry run or rolled back
                status_str = "completed" if dry_run else "rolled_back"
                cursor.execute("""
                    UPDATE catalog_import_batches
                    SET valid_rows = ?, invalid_rows = ?, status = ?,
                        log_summary = ?
                    WHERE id = ?;
                """, (
                    valid_count, invalid_count, status_str,
                    f"Dry run preview: {valid_count} valid, {invalid_count} errors." if dry_run else f"Rolled back due to {invalid_count} errors.",
                    batch_id
                ))
                conn.commit()

            summary = {
                "success": True,
                "batch_id": batch_id,
                "batch_number": batch_number,
                "dry_run": dry_run,
                "total_rows": len(rows),
                "valid_rows": valid_count,
                "invalid_rows": invalid_count,
                "created_products": created_products,
                "created_variants": created_variants,
                "row_details": validated_rows
            }
            conn.close()
            return summary

        except Exception as e:
            conn.rollback()
            conn.close()
            return {"success": False, "error": f"Import transaction failed: {str(e)}"}
