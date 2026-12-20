# KPI definitions and results (Olist, orders placed Sep 2016 to Oct 2018)

Run: `python src/kpis.py data/raw data/processed`

| KPI | Definition | Denominator | Result |
|---|---|---|---|
| On-time delivery rate | delivered date <= estimated date (calendar dates) | 96,470 delivered orders with both dates | 93.23% |
| Cancellation rate | status = canceled | all 99,441 placed orders | 0.63% |
| Delivery duration | purchase to customer delivery, mean | eligible delivered orders | 12.56 days |
| Delay | delivered minus estimated, mean (negative = early) | eligible delivered orders | -11.88 days |
| Delay, late orders only | same, where delay > 0 | 6,534 late orders | 10.62 days |
| Processing time | purchase to carrier handover, mean | 97,492 orders with a valid handover date | 3.24 days |
| Rating, on time vs late | latest review per order | 89,443 / 6,381 reviewed orders | 4.29 / 2.27 |
| 1-2 star share, on time vs late | as above | as above | 9.27% / 62.42% |

## Exclusions and limitations
- 8 orders marked delivered have no delivery date: excluded from delivery KPIs.
- Processing time excludes 1,783 orders with no handover date and 166 with handover before purchase.
- "unavailable" orders (609) are not counted as cancellations.
- Orders with several categories or sellers count once in each, so segment totals exceed the order total.
- Segments with fewer than 30 eligible delivered orders are flagged `small_sample`.
- The data has no carrier name, so carriers cannot be compared.
- Late delivery is associated with lower ratings; this does not prove it is the only cause.
