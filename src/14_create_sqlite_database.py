
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

DB_PATH = PROCESSED / "zippto_analysis.db"

# CSV files to load into SQLite
FILES = {
    "cleaned_orders": PROCESSED / "cleaned_orders.csv",
    "cleaned_refunds": PROCESSED / "cleaned_refunds.csv",
    "unit_economics_by_city_hour": PROCESSED / "unit_economics_by_city_hour.csv",
    "raw_orders": RAW / "orders.csv",
    "experiment_assignment": RAW / "experiment_assignment.csv",
}

def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        for table_name, file_path in FILES.items():
            if not file_path.exists():
                raise FileNotFoundError(
                    f"Required CSV not found: {file_path}"
                )

            print(f"\nLoading: {file_path.name}")

            df = pd.read_csv(file_path)

            df.to_sql(
                table_name,
                conn,
                if_exists="replace",
                index=False
            )

            print(f"Table: {table_name}")
            print(f"Rows: {len(df):,}")
            print(f"Columns: {len(df.columns)}")

        tables = pd.read_sql_query(
            "SELECT name FROM sqlite_master WHERE type='table'",
            conn
        )

        print("\nDATABASE TABLES")
        print(tables.to_string(index=False))

    print(f"\nDatabase created successfully: {DB_PATH}")

if __name__ == "__main__":
    main()
