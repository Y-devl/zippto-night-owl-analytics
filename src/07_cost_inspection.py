
from pathlib import Path
import pandas as pd
import json

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

# Load cost assumptions
with open(RAW_DIR / "cost_sheet.json", "r") as file:
    costs = json.load(file)

print("=" * 60)
print("ZIPPTO COST ASSUMPTIONS")
print("=" * 60)

for key, value in costs.items():
    print(f"{key}: {value}")

# Load rider cost by hour
rider_cost = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

print("\nRIDER COST BY HOUR")
print(rider_cost.to_string(index=False))

# Load store details
stores = pd.read_csv(RAW_DIR / "stores.csv")

print("\nSTORE DETAILS")
print(stores.to_string(index=False))

print("\nNight-enabled stores:")
print(stores["night_enabled"].value_counts())

print("\nTotal stores:", len(stores))
print("Night-enabled stores:", stores["night_enabled"].sum())
