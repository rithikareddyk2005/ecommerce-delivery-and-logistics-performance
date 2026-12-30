
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. Set project folder paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_FOLDER = PROJECT_ROOT / "data" / "raw"
OUTPUT_FOLDER = PROJECT_ROOT / "data" / "processed"
REPORT_FOLDER = PROJECT_ROOT / "reports"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. Load datasets
# --------------------------------------------------

orders = pd.read_csv(
    RAW_FOLDER / "olist_orders_dataset.csv"
)

customers = pd.read_csv(
    RAW_FOLDER / "olist_customers_dataset.csv"
)

print("Datasets loaded successfully.")

original_order_count = len(orders)

# --------------------------------------------------
# 3. Check required columns
# --------------------------------------------------

required_order_columns = [
    "order_id",
    "customer_id",
    "order_status",
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in required_order_columns:
    if column not in orders.columns:
        raise ValueError(f"Missing required column: {column}")

# --------------------------------------------------
# 4. Remove duplicate order IDs
# --------------------------------------------------

duplicate_order_count = orders["order_id"].duplicated().sum()

orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

# --------------------------------------------------
# 5. Convert date columns
# --------------------------------------------------

date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

invalid_date_counts = {}

for column in date_columns:

    original_values = orders[column].notna()

    orders[column] = pd.to_datetime(
        orders[column],
        errors="coerce"
    )

    invalid_date_counts[column] = int(
        (original_values & orders[column].isna()).sum()
    )

# --------------------------------------------------
# 6. Standardize order status
# --------------------------------------------------

orders["order_status"] = (
    orders["order_status"]
    .astype("string")
    .str.strip()
    .str.lower()
)

# --------------------------------------------------
# 7. Check timestamp sequence anomalies
# --------------------------------------------------

purchase = orders["order_purchase_timestamp"]
approval = orders["order_approved_at"]
carrier = orders["order_delivered_carrier_date"]
delivery = orders["order_delivered_customer_date"]

orders["purchase_after_approval"] = (
    purchase.notna()
    & approval.notna()
    & (purchase > approval)
)

orders["approval_after_carrier"] = (
    approval.notna()
    & carrier.notna()
    & (approval > carrier)
)

orders["carrier_after_delivery"] = (
    carrier.notna()
    & delivery.notna()
    & (carrier > delivery)
)

# --------------------------------------------------
# 8. Merge customer information
# --------------------------------------------------

customer_columns = [
    "customer_id",
    "customer_city",
    "customer_state"
]

customers_selected = customers[customer_columns].copy()

if customers_selected["customer_id"].duplicated().any():
    raise ValueError(
        "Duplicate customer IDs found. "
        "Review the customer dataset before merging."
    )

orders = orders.merge(
    customers_selected,
    on="customer_id",
    how="left",
    validate="many_to_one",
    indicator=True
)

unmatched_customer_count = int(
    (orders["_merge"] == "left_only").sum()
)

orders = orders.drop(columns=["_merge"])

# --------------------------------------------------
# 9. Create anomaly summary
# --------------------------------------------------

anomaly_counts = {
    "Purchase after approval": int(
        orders["purchase_after_approval"].sum()
    ),
    "Approval after carrier handover": int(
        orders["approval_after_carrier"].sum()
    ),
    "Carrier handover after delivery": int(
        orders["carrier_after_delivery"].sum()
    )
}

# --------------------------------------------------
# 10. Save cleaned dataset
# --------------------------------------------------

output_file = OUTPUT_FOLDER / "cleaned_orders.csv"

orders.to_csv(output_file, index=False)

# --------------------------------------------------
# 11. Save quality summary
# --------------------------------------------------

summary_file = REPORT_FOLDER / "cleaning_summary.txt"

with open(summary_file, "w", encoding="utf-8") as file:

    file.write("ECOMMERCE DATA CLEANING SUMMARY\n")
    file.write("=" * 40 + "\n\n")

    file.write(f"Original orders: {original_order_count}\n")
    file.write(f"Duplicate order IDs removed: {duplicate_order_count}\n")
    file.write(f"Final cleaned orders: {len(orders)}\n")
    file.write(
        f"Unmatched customer records: {unmatched_customer_count}\n\n"
    )

    file.write("Invalid date values:\n")

    for column, count in invalid_date_counts.items():
        file.write(f"{column}: {count}\n")

    file.write("\nTimestamp sequence anomalies:\n")

    for name, count in anomaly_counts.items():
        file.write(f"{name}: {count}\n")

    file.write(
        "\nMissing timestamps were preserved. "
        "Timestamp anomalies were flagged, not deleted.\n"
    )

print("\nDATA CLEANING COMPLETED!")
print(f"Original orders: {original_order_count}")
print(f"Final orders: {len(orders)}")
print(f"Duplicate order IDs removed: {duplicate_order_count}")
print(f"Unmatched customers: {unmatched_customer_count}")
print(f"\nCleaned file saved at: {output_file}")
print(f"Summary saved at: {summary_file}")
