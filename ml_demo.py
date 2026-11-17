"""Run the experimental MaterialIQ baseline forecast engine from the CLI.

Usage: python ml_demo.py --material-id 17 --days 30
"""
import argparse
import json
import sqlite3

from ml.forecast_engine import build_material_forecast


def main():
    parser = argparse.ArgumentParser(description="MaterialIQ experimental price forecast")
    parser.add_argument("--material-id", type=int, required=True)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--supplier-id", type=int, default=None)
    parser.add_argument("--verified-only", action="store_true")
    args = parser.parse_args()

    connection = sqlite3.connect("materialiq.db")
    connection.row_factory = sqlite3.Row
    try:
        result = build_material_forecast(
            connection,
            args.material_id,
            horizon_days=args.days,
            include_sample=not args.verified_only,
            supplier_id=args.supplier_id,
        )
        print(json.dumps(result, indent=2, default=str))
    finally:
        connection.close()


if __name__ == "__main__":
    main()
