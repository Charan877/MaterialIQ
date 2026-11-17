# MaterialIQ: Intelligent Price Forecasting for Interior Businesses

MaterialIQ is a centralized price intelligence and procurement support platform built specifically for interior businesses, interior designers, contractors, and fitout firms. 

Stage 1 delivers a fully working prototype to track material prices, compare supplier quotations, analyze historical price movements, and estimate project material costs.

---

## Stage 1 Features

1. **Procurement Dashboard**
   - Clean, modern, responsive interface with high-contrast architectural styling.
   - Real-time business metrics: total materials, active suppliers, historical quotations, and materials with recent price increases.
   - Interactive trend preview chart (Chart.js) showing price evolution across key interior materials.
   - Quick activity feed showing recent quotations and clear sample data indicators.

2. **Material Catalog Management**
   - Full CRUD support (Add, View, Edit, Delete) for interior materials.
   - Tracks material name, category (Plywood, MDF Boards, Laminates, Tiles, Hardware, Paints & Finishes, Glass), brand, specifications, unit of measurement, and description.
   - Individual material detail view displaying full quotation history, key price metrics (latest, previous, min, max, average), and price movement percentages.

3. **Supplier Directory Management**
   - Maintain vendor directory including timber depots, hardware dealers, and tile studios.
   - Store supplier name, contact person, phone, email, market location, and commercial notes.
   - View all historical quotations provided by each supplier.

4. **Material Price Tracking**
   - Record dated supplier quotations without overwriting historical records.
   - Capture material, supplier, price, standard unit, quotation date, source type (Invoice, Quotation, Price List, Phone Inquiry), and notes.
   - Clear distinction between demonstration sample data (`[Sample Data]`) and user-entered quotes (`[Verified Quote]`).
   - Multi-parameter filtering by material, supplier, source, date range, and data type.

5. **Historical Price Analytics**
   - Interactive Chart.js time-series trendline for any material.
   - Automated metrics powered by **Pandas**: latest price, previous price, absolute change ($\Delta$), percentage change ($\% \Delta$), standard deviation, and min/max/average prices.
   - Supplier Price Comparison Matrix: side-by-side comparison across vendors with automatic identification of the lowest price supplier.
   - Date range and supplier filtering.

6. **Interior Project Cost Calculator**
   - Dynamic Bill of Quantities (BOQ) estimator for residential and commercial fitouts.
   - Add multiple materials with dynamic line-item addition.
   - Auto-populates standard units and latest recorded quotations from the database.
   - Real-time JavaScript line-total and grand-total calculation with server-side validation.
   - Prominent exclusion disclosure: explicitly states that estimates reflect raw material costs only and exclude site labour, transport, cutting wastage contingency (5–10%), and GST.
   - Printable / exportable clean quotation sheet.

7. **Stage 3 Machine-Learning Forecasting Roadmap**
   - Data Readiness Assessment: live audit of tracked materials against time-series observation thresholds.
   - Outlines planned Stage 3 regression and time-series architectures (ARIMA, Scikit-learn regressors, chronological rolling-window backtesting).

---

## Technology Stack

- **Backend:** Python 3 (Flask 3.1)
- **Data Engine:** Pandas 3.0 & NumPy 2.5
- **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.3 & Bootstrap Icons
- **Visualizations:** Chart.js 4.4
- **Database:** SQLite 3 (designed with ANSI-SQL standard types for seamless migration to MySQL)

---

## Installation & Setup

### Prerequisites
- Python 3.10+ (tested on Python 3.15)
- pip package manager

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize and Seed the Database
The application automatically creates and populates the SQLite database with realistic demonstration interior materials, suppliers, and quotations upon first launch. Alternatively, you can seed it directly:
```bash
python seed_data.py
```

### 3. Run the Application
```bash
python app.py
```
By default, the server runs at:
```
http://127.0.0.1:5000
```

Open `http://127.0.0.1:5000` in any web browser.

---

## Database Schema & MySQL Migration Guide

The SQLite database (`materialiq.db`) is structured to allow direct migration to MySQL when scaling to production:

| SQLite Schema | MySQL Equivalent | Description |
|---|---|---|
| `materials` | `materials` | Catalog of interior materials with categories and units |
| `suppliers` | `suppliers` | Vendor directory with contact and location details |
| `price_records` | `price_records` | Preserved time-series quotations referencing material and supplier |
| `project_estimates` | `project_estimates` | BOQ estimates for projects |
| `estimate_items` | `estimate_items` | Itemized line items per project estimate |

### Data Type Mapping for MySQL:
- `INTEGER PRIMARY KEY AUTOINCREMENT` $\rightarrow$ `INT AUTO_INCREMENT PRIMARY KEY`
- `REAL` $\rightarrow$ `DECIMAL(12, 2)` or `DOUBLE`
- `TEXT` $\rightarrow$ `VARCHAR(255)` / `TEXT`
- `DATE` $\rightarrow$ `DATE`
- `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` $\rightarrow$ `DATETIME DEFAULT CURRENT_TIMESTAMP`

---

## Project Structure

```
MaterialIQ/
├── app.py                   # Flask application factory, Jinja filters & endpoints
├── config.py                # App configuration & currency formatting
├── database.py              # SQLite schema DDL, indexes, & connection helper
├── seed_data.py             # Realistic sample interior dataset
├── requirements.txt         # Python dependencies
├── README.md                # Documentation & setup guide
├── routes/
│   ├── __init__.py
│   ├── dashboard.py         # Dashboard analytics & summary metrics
│   ├── materials.py         # Materials catalog CRUD & detail views
│   ├── suppliers.py         # Suppliers directory CRUD & quotations
│   ├── prices.py            # Preserved price quotations tracking
│   ├── analytics.py         # Historical price analytics & supplier comparisons (Pandas)
│   ├── calculator.py        # Project cost calculator & printable BOQ
│   └── forecasting.py       # Stage 3 ML roadmap & data readiness assessment
├── static/
│   └── css/
│       └── style.css        # Clean interior architectural styling
└── templates/
    ├── base.html            # Main layout, sidebar navigation, disclaimers
    ├── dashboard.html       # Overview dashboard with charts & feeds
    ├── about.html           # System architecture & documentation
    ├── materials/           # Materials catalog templates
    ├── suppliers/           # Suppliers directory templates
    ├── prices/              # Price tracking templates
    ├── analytics/           # Price analytics templates
    ├── calculator/          # Cost calculator & BOQ templates
    └── forecasting/         # Stage 3 ML roadmap templates
```
