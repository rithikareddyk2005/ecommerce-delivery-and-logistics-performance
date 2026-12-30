
import pandas as pd
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]

file_path = project_root / "data" / "processed" / "cleaned_orders.csv"

df = pd.read_csv(file_path)

print("\nFINAL DATA QUALITY VALIDATION")
print("=" * 40)

# 1. Check row and column count
print("\n1. Dataset dimensions:")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# 2. Check duplicate order IDs
print("\n2. Duplicate order IDs:")
print(df["order_id"].duplicated().sum())

# 3. Check unique order IDs
print("\n3. Unique order IDs:")
print(df["order_id"].nunique())

# 4. Check missing values
print("\n4. Missing values:")
print(df.isnull().sum())

# 5. Check order status distribution
print("\n5. Order status distribution:")
print(df["order_status"].value_counts())

# 6. Check timestamp anomaly flags
print("\n6. Timestamp anomaly counts:")

flags = [
    "purchase_after_approval",
    "approval_after_carrier",
    "carrier_after_delivery"
]

for column in flags:
    print(column, ":", df[column].sum())

# 7. Check customer information
print("\n7. Missing customer city:")
print(df["customer_city"].isnull().sum())

print("\nMissing customer state:")
print(df["customer_state"].isnull().sum())

print("\nVALIDATION COMPLETED")
