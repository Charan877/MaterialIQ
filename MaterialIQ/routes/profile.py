from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db
import re

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')

def validate_gstin(gstin):
    """
    Validate Indian Goods and Services Tax Identification Number (GSTIN) format.
    Standard structure: 15 alphanumeric characters.
    - 2 digits: State Code (e.g., 29 for Karnataka)
    - 5 uppercase letters: PAN Entity Characters
    - 4 digits: PAN Serial
    - 1 letter: PAN Check character
    - 1 character: Entity number for same PAN within state (1-9, A-Z)
    - 'Z': Default 14th character
    - 1 character: Checksum digit/letter
    Returns: (is_valid: bool, error_message: str or None)
    """
    if not gstin or not gstin.strip():
        # GSTIN is optional until configured by business owner
        return True, None

    cleaned = gstin.strip().upper()
    pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
    
    if len(cleaned) != 15:
        return False, f"Invalid GSTIN format. GSTIN must be exactly 15 characters long (provided {len(cleaned)})."

    if not re.match(pattern, cleaned):
        return False, "Invalid GSTIN format. Expected 15-character Indian GSTIN format (e.g., 29ABCDE1234F1Z5)."

    return True, None

@profile_bp.route('', strict_slashes=False)
@profile_bp.route('/', strict_slashes=False)
def index():
    """Display Marva Granites & Marbles business profile and procurement scope."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM business_profile LIMIT 1;")
    profile = cursor.fetchone()
    
    # Also fetch quick counts of granite and marble inventory
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN category = 'Granite' THEN 1 ELSE 0 END) as granite_count,
            SUM(CASE WHEN category = 'Marble' THEN 1 ELSE 0 END) as marble_count,
            COUNT(*) as total_materials
        FROM materials WHERE is_active = 1;
    """)
    stone_stats = cursor.fetchone()
    conn.close()

    return render_template('profile/index.html', profile=profile, stone_stats=stone_stats)

@profile_bp.route('/edit', methods=['GET', 'POST'])
def edit():
    """Edit business profile details with format validation for GSTIN."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM business_profile LIMIT 1;")
    profile = cursor.fetchone()

    if request.method == 'POST':
        name = request.form.get('name', '').strip() or 'Marva Granites & Marbles'
        tagline = request.form.get('tagline', '').strip()
        gstin_raw = request.form.get('gstin', '').strip()
        address = request.form.get('address', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        website = request.form.get('website', '').strip()
        categories = request.form.get('categories', '').strip() or 'Granite, Marble, and Interior Materials'

        # GSTIN Format Validation
        is_valid_gstin, gstin_err = validate_gstin(gstin_raw)
        if not is_valid_gstin:
            flash(gstin_err, "danger")
            form_data = {
                'name': name,
                'tagline': tagline,
                'gstin': gstin_raw,
                'address': address,
                'phone': phone,
                'email': email,
                'website': website,
                'categories': categories,
                'logo_path': profile['logo_path'] if profile else '/static/img/marva_logo.svg'
            }
            conn.close()
            return render_template('profile/edit.html', profile=form_data)

        gstin_cleaned = gstin_raw.upper() if gstin_raw else None

        cursor.execute("""
            UPDATE business_profile
            SET name = ?, tagline = ?, gstin = ?, address = ?, phone = ?, 
                email = ?, website = ?, categories = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?;
        """, (name, tagline, gstin_cleaned, address or None, phone or None, 
              email or None, website or None, categories, profile['id']))

        conn.commit()
        conn.close()
        flash("Business profile updated successfully.", "success")
        return redirect(url_for('profile.index'))

    conn.close()
    return render_template('profile/edit.html', profile=profile)
