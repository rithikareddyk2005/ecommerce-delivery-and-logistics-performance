
import pandas as pd

# Load original orders dataset
df = pd.read_csv("data/raw/olist_orders_dataset.csv")

# Convert date columns
date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:
    df[column] = pd.to_datetime(df[column], errors="coerce")

print("=" * 60)
print("DELIVERED ORDER INVESTIGATION")
print("=" * 60)

# Find delivered orders with missing dates
delivered = df[df["order_status"] == "delivered"]

print("\nTotal delivered orders:", len(delivered))

for column in date_columns:
    missing = delivered[delivered[column].isna()]

    print("\nColumn:", column)
    print("Missing count:", len(missing))

    if len(missing) > 0:
        print(missing[["order_id", column]].to_string(index=False))

# Check whether dates follow the correct sequence
print("\nDATE SEQUENCE INVESTIGATION")

valid_dates = df.dropna(subset=[
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date"
]).copy()

invalid_sequence = valid_dates[
    (valid_dates["order_purchase_timestamp"] >
     valid_dates["order_approved_at"]) |
    (valid_dates["order_approved_at"] >
     valid_dates["order_delivered_carrier_date"]) |
    (valid_dates["order_delivered_carrier_date"] >
     valid_dates["order_delivered_customer_date"])
]

print("\nOrders with incorrect date sequence:")
print(len(invalid_sequence))

print("\nInvestigation completed!")


# ==========================================
# DETAILED DATE SEQUENCE ANALYSIS
# ==========================================

print("\nDETAILED DATE SEQUENCE ANALYSIS")

# Rule 1: Purchase should not be after approval
rule1 = (
    valid_dates["order_purchase_timestamp"] >
    valid_dates["order_approved_at"]
)

# Rule 2: Approval should not be after carrier handover
rule2 = (
    valid_dates["order_approved_at"] >
    valid_dates["order_delivered_carrier_date"]
)

# Rule 3: Carrier handover should not be after delivery
rule3 = (
    valid_dates["order_delivered_carrier_date"] >
    valid_dates["order_delivered_customer_date"]
)

print("\nPurchase after approval:", rule1.sum())

print("Approval after carrier handover:", rule2.sum())

print("Carrier handover after delivery:", rule3.sum())

# Count orders violating multiple rules
print("\nNumber of orders violating multiple rules:")

print(
    "Two or more violations:",
    ((rule1.astype(int) +
      rule2.astype(int) +
      rule3.astype(int)) >= 2).sum()
)

# Display sample problematic orders
problem_orders = valid_dates[rule1 | rule2 | rule3].copy()

print("\nSample problematic orders:")

print(
    problem_orders[
        [
            "order_id",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date"
        ]
    ].head(20).to_string(index=False)
)

# ==========================================
# EXPORT DATE SEQUENCE ANOMALIES
# ==========================================

print("\nEXPORTING DATE ANOMALIES")

# Create a copy of problematic orders
anomalies = valid_dates[rule1 | rule2 | rule3].copy()

# Add individual violation indicators
anomalies["purchase_after_approval"] = rule1
anomalies["approval_after_carrier"] = rule2
anomalies["carrier_after_delivery"] = rule3

# Add a description of the problem
def identify_problem(row):
    problems = []

    if row["purchase_after_approval"]:
        problems.append("Purchase after approval")

    if row["approval_after_carrier"]:
        problems.append("Approval after carrier handover")

    if row["carrier_after_delivery"]:
        problems.append("Carrier handover after delivery")

    return "; ".join(problems)

anomalies["anomaly_reason"] = anomalies.apply(
    identify_problem, axis=1
)

# Save the report
anomalies.to_csv(
    "reports/date_sequence_anomalies.csv",
    index=False
)

print("Total flagged orders:", len(anomalies))
print("Anomaly report saved successfully!")
