from flask import Flask, render_template, redirect, url_for, flash, request
from config import Config
from database import init_db
from seed_data import seed_database
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize database and auto-seed if needed
    with app.app_context():
        init_db()
        seed_database(force=False)

    # Register blueprints
    from routes.dashboard import dashboard_bp
    from routes.materials import materials_bp
    from routes.suppliers import suppliers_bp
    from routes.prices import prices_bp
    from routes.analytics import analytics_bp
    from routes.calculator import calculator_bp
    from routes.forecasting import forecasting_bp
    from routes.profile import profile_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(materials_bp)
    app.register_blueprint(suppliers_bp)
    app.register_blueprint(prices_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(calculator_bp)
    app.register_blueprint(forecasting_bp)
    app.register_blueprint(profile_bp)

    # Global context processor to make Marva business profile available to all templates
    @app.context_processor
    def inject_business_profile():
        try:
            from database import get_db
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM business_profile LIMIT 1;")
            profile = cursor.fetchone()
            conn.close()
            return {'business_profile': profile}
        except Exception:
            return {'business_profile': None}

    # Custom Jinja filters
    @app.template_filter('currency')
    def currency_filter(value):
        if value is None:
            return f"{Config.CURRENCY} 0.00"
        try:
            val = float(value)
            # Format with 2 decimal places and standard comma separation
            return f"{Config.CURRENCY} {val:,.2f}"
        except (ValueError, TypeError):
            return f"{Config.CURRENCY} {value}"

    @app.template_filter('pct')
    def pct_filter(value):
        if value is None:
            return "0.0%"
        try:
            val = float(value)
            prefix = "+" if val > 0 else ""
            return f"{prefix}{val:.2f}%"
        except (ValueError, TypeError):
            return f"{value}%"

    @app.route('/about')
    def about():
        sources = []
        try:
            from database import get_db
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM source_registry ORDER BY reliability_score DESC, name ASC;")
            sources = cursor.fetchall()
            conn.close()
        except Exception:
            sources = []
        return render_template('about.html', sources=sources)

    @app.route('/favicon.ico')
    def favicon():
        # Minimal SVG favicon matching MaterialIQ architectural icon
        svg_icon = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#0f172a"/><path d="M6 10 L16 4 L26 10 L16 16 Z" fill="#2563eb"/><path d="M6 16 L16 22 L26 16" stroke="#d97706" stroke-width="2.5" fill="none"/><path d="M6 22 L16 28 L26 22" stroke="#cbd5e1" stroke-width="2.5" fill="none"/></svg>'
        return svg_icon, 200, {'Content-Type': 'image/svg+xml'}

    @app.route('/reset-sample-data', methods=['POST'])
    def reset_sample_data():
        try:
            seed_database(force=True)
            flash("Demonstration sample dataset has been successfully reset to initial baseline.", "success")
        except Exception as e:
            flash(f"Error resetting database: {str(e)}", "danger")
        return redirect(url_for('dashboard.index'))

    return app

app = create_app()

if __name__ == '__main__':
    # Run locally on port 5000
    app.run(host='127.0.0.1', port=5000, debug=True)
