
import pandas as pd

# Load the original orders dataset
df = pd.read_csv("data/raw/olist_orders_dataset.csv")

print("=" * 60)
print("ORDER DATA ANALYSIS")
print("=" * 60)

# 1. Total number of orders
print("\n1. Total Orders:")
print(len(df))

# 2. Order status distribution
print("\n2. Order Status Distribution:")
print(df["order_status"].value_counts(dropna=False))

# 3. Check missing dates
date_columns = [
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date"
]

print("\n3. Missing Dates by Order Status:")

for column in date_columns:
    print("\nColumn:", column)
    print(
        df.groupby("order_status", dropna=False)[column]
        .apply(lambda x: x.isnull().sum())
    )

# 4. Check invalid dates
print("\n4. Invalid Date Values:")

for column in date_columns:
    converted = pd.to_datetime(df[column], errors="coerce")

    invalid_count = (
        df[column].notna() & converted.isna()
    ).sum()

    print(column, ":", invalid_count)

# 5. Check duplicate order IDs
print("\n5. Duplicate Order IDs:")
print(df["order_id"].duplicated().sum())

# 6. Check unique order IDs
print("\n6. Unique Order IDs:")
print(df["order_id"].nunique())

print("\nORDER ANALYSIS COMPLETED!")
