from pathlib import Path
import pandas as pd
import json

# Project ke raw data folder ka path
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

print("=" * 60)
print("ZIPPT0 NIGHT OWL - INITIAL DATA INSPECTION")
print("=" * 60)

# CSV files inspect karo
csv_files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv",
]

for file_name in csv_files:
    file_path = DATA_DIR / file_name

    print(f"\n\n{'=' * 60}")
    print(f"FILE: {file_name}")
    print("=" * 60)

    df = pd.read_csv(file_path, low_memory=False)

    print(f"\nRows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes.to_string())

    print("\nMissing values:")
    print(df.isnull().sum().to_string())

    print(f"\nCompletely duplicated rows: {df.duplicated().sum():,}")

    print("\nFirst 3 records:")
    print(df.head(3).to_string(index=False))

# JSON cost assumptions inspect karo
json_path = DATA_DIR / "cost_sheet.json"

print(f"\n\n{'=' * 60}")
print("FILE: cost_sheet.json")
print("=" * 60)

with open(json_path, "r", encoding="utf-8") as file:
    cost_data = json.load(file)

print(json.dumps(cost_data, indent=4))

# Business questions read karo
questions_path = DATA_DIR / "questions.md"

print(f"\n\n{'=' * 60}")
print("FILE: questions.md")
print("=" * 60)

print(questions_path.read_text(encoding="utf-8"))

print("\n\nInspection completed successfully!")
