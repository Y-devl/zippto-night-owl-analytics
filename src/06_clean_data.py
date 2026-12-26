
from pathlib import Path
import pandas as pd

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load raw data
df = pd.read_csv(RAW_DIR / "orders.csv", low_memory=False)

print("=" * 60)
print("ZIPPTO DATA CLEANING")
print("=" * 60)

print(f"\nRaw rows: {len(df):,}")

# 1. Normalize city names
city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}

df["city_normalized"] = (
    df["city"].astype(str).str.strip().str.lower().map(city_map)
)

print("\nUnmapped city rows:", df["city_normalized"].isna().sum())

# 2. Convert all timestamps to IST
app_mask = df["source_system"].eq("app")
legacy_mask = df["source_system"].eq("legacy_pos")

app_time = pd.to_datetime(
    df.loc[app_mask, "created_at"], errors="coerce"
).dt.tz_localize("Asia/Kolkata")

legacy_time = pd.to_datetime(
    df.loc[legacy_mask, "created_at"], errors="coerce", utc=True
).dt.tz_convert("Asia/Kolkata")

df["created_at_ist"] = pd.Series(
    pd.NaT, index=df.index, dtype="datetime64[ns]"
)

df.loc[app_mask, "created_at_ist"] = app_time.dt.tz_localize(None)
df.loc[legacy_mask, "created_at_ist"] = legacy_time.dt.tz_localize(None)

print("Invalid timestamps:", df["created_at_ist"].isna().sum())

# 3. Separate refunds from normal orders
refunds = df[df["status"].str.upper().eq("REFUNDED")].copy()
orders = df[~df["status"].str.upper().eq("REFUNDED")].copy()

# 4. Remove duplicate IDs after normalization
orders = orders.drop_duplicates(subset="order_id", keep="first")
refunds = refunds.drop_duplicates(subset="order_id", keep="first")

# 5. Exclude test orders
orders = orders[~orders["is_test"]].copy()
refunds = refunds[~refunds["is_test"]].copy()

# 6. Keep delivered orders only
delivered = orders[
    orders["status"].str.upper().eq("DELIVERED")
].copy()

# 7. Keep refund rows separately
# Refund GMV is negative and will be used for financial calculations.

# 8. Add useful time columns
for data in [delivered, refunds]:
    data["hour_ist"] = data["created_at_ist"].dt.hour
    data["date_ist"] = data["created_at_ist"].dt.date
    data["week_ist"] = data["created_at_ist"].dt.to_period("W").astype(str)
    data["hour_band"] = data["hour_ist"].apply(
        lambda hour: "Night" if 0 <= hour < 4 else "Day"
    )

# Save cleaned datasets
delivered.to_csv(PROCESSED_DIR / "cleaned_orders.csv", index=False)
refunds.to_csv(PROCESSED_DIR / "cleaned_refunds.csv", index=False)

print("\n" + "=" * 60)
print("CLEANING SUMMARY")
print("=" * 60)

print(f"Raw rows: {len(df):,}")
print(f"Normal order rows after deduplication and test exclusion: {len(orders):,}")
print(f"Delivered orders: {len(delivered):,}")
print(f"Refund rows after deduplication and test exclusion: {len(refunds):,}")

print("\nDelivered orders by city:")
print(delivered["city_normalized"].value_counts())

print("\nDelivered orders by hour band:")
print(delivered["hour_band"].value_counts())

print("\nSaved files:")
print(PROCESSED_DIR / "cleaned_orders.csv")
print(PROCESSED_DIR / "cleaned_refunds.csv")

print("\nData cleaning completed!")
