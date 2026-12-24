
import pandas as pd
from pathlib import Path

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR / "data" / "processed" / "dashboard_data.csv"
)

OUTPUT_DIR = PROJECT_DIR / "data" / "public"
OUTPUT_FILE = OUTPUT_DIR / "dashboard_summary.csv"

# Read original private dataset
df = pd.read_csv(INPUT_FILE)

# Convert timestamps
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Calculate week number
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

df["week_number"] = (
    (df["created_at_ist"] - launch_date).dt.days // 7
) + 1

# Keep only fields required for dashboard analysis
safe_df = df[
    [
        "city_clean",
        "order_hour",
        "time_period",
        "week_number",
        "gmv",
        "cm_before_store_cost",
        "is_on_time",
        "experiment_group"
    ]
].copy()

# Aggregate orders into groups
summary = (
    safe_df.groupby(
        [
            "city_clean",
            "order_hour",
            "time_period",
            "week_number",
            "experiment_group"
        ],
        dropna=False
    )
    .agg(
        total_orders=("gmv", "size"),
        total_gmv=("gmv", "sum"),
        total_margin=("cm_before_store_cost", "sum"),
        average_gmv=("gmv", "mean"),
        average_margin=("cm_before_store_cost", "mean"),
        on_time_orders=("is_on_time", "sum")
    )
    .reset_index()
)

# Save aggregated dashboard dataset
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
summary.to_csv(OUTPUT_FILE, index=False)

print("Public dashboard dataset created successfully!")
print("Rows:", len(summary))
print("Columns:", summary.columns.tolist())
print("Output:", OUTPUT_FILE)
