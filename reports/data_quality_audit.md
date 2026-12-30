
# Data Quality Audit
## Project: E-Commerce Delivery & Logistics Performance Analysis
## Role: Member 1 - Data Collection & Cleaning

### 1. Initial Inspection

Nine Olist CSV datasets were inspected using Python and Pandas.

### 2. Findings

- Customers: No missing values or duplicate rows.
- Geolocation: 261831 duplicate rows identified.
- Orders: Missing values found in three delivery-related date columns.
- Order Items: No missing values or duplicate rows.
- Payments: No missing values or duplicate rows.
- Reviews: Missing review titles and messages identified.
- Products: Missing product category and product attribute values.
- Sellers: No missing values or duplicate rows.
- Category Translation: No missing values or duplicate rows.

### 3. Cleaning Decisions Pending

1. Investigate geolocation duplicates.
2. Analyse missing order dates against order statuses.
3. Investigate missing review comments.
4. Investigate missing product attributes.
5. Validate date columns and order statuses.

### 4. Important Note

Original raw datasets will be preserved.
No records will be removed without investigating
the reason for the data-quality issue.
