
# Data Dictionary
## E-Commerce Delivery & Logistics Performance Analysis

### Dataset Information

- Dataset name: Cleaned Orders Dataset
- Source: Olist Brazilian E-Commerce Public Dataset
- File name: cleaned_orders.csv
- Original records: 99,441
- Final records: 99,441
- Total columns: 13
- Record granularity: One row per order

### Column Descriptions

| Column Name | Data Type | Description |
|---|---|---|
| order_id | String | Unique identifier for each order |
| customer_id | String | Unique identifier of the customer |
| order_status | String | Current or final status of the order |
| order_purchase_timestamp | Datetime | Date and time when the order was placed |
| order_approved_at | Datetime | Date and time when payment was approved |
| order_delivered_carrier_date | Datetime | Date and time when the order was handed to the carrier |
| order_delivered_customer_date | Datetime | Date and time when the order was delivered to the customer |
| order_estimated_delivery_date | Datetime | Estimated delivery date provided for the order |
| purchase_after_approval | Boolean | Indicates whether purchase time is later than approval time |
| approval_after_carrier | Boolean | Indicates whether approval time is later than carrier handover time |
| carrier_after_delivery | Boolean | Indicates whether carrier handover time is later than customer delivery time |
| customer_city | String | City associated with the customer |
| customer_state | String | State associated with the customer |

### Data Cleaning Operations

1. Loaded the original orders and customers datasets.
2. Checked and removed duplicate order IDs.
3. Converted order timestamp columns into datetime format.
4. Standardized order status values by removing extra spaces and converting them to lowercase.
5. Checked timestamp sequence anomalies.
6. Merged customer city and state information using customer_id.
7. Verified that the customer merge did not increase the order count.
8. Preserved missing timestamps instead of filling them with assumed values.
9. Flagged timestamp anomalies instead of deleting affected orders.

### Data Quality Observations

- Original order records: 99,441
- Final order records: 99,441
- Duplicate order IDs removed: 0
- Unmatched customer records: 0
- Invalid timestamp values: 0
- Approval after carrier handover anomalies: 1,359
- Carrier handover after delivery anomalies: 23

### Important Notes

- Each row represents one order.
- Missing timestamps are retained because some orders may not have reached the corresponding delivery stage.
- Timestamp anomaly flags identify suspicious date sequences and do not automatically indicate incorrect source data.
- Customer city and state information comes from the customer dataset.
- Raw source files are preserved separately and are not modified by the cleaning program.
