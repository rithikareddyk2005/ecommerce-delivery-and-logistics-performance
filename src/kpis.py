"""Delivery KPIs for the Olist data. Usage: python src/kpis.py <raw_dir> <out_dir>"""
import sys
from pathlib import Path
import pandas as pd

MIN_N = 30  # segments with fewer eligible delivered orders are flagged


def read(raw, name):
    hits = sorted(Path(raw).glob(f"*{name}*.csv"))
    if not hits:
        raise FileNotFoundError(name)
    return pd.read_csv(hits[0])


def build_orders(raw):
    """One row per order with delivery measures and latest review score."""
    o = read(raw, "olist_orders_dataset")
    assert o.order_id.is_unique
    for c in ["order_purchase_timestamp", "order_delivered_carrier_date",
              "order_delivered_customer_date", "order_estimated_delivery_date"]:
        o[c] = pd.to_datetime(o[c])
    days = lambda a, b: (a - b).dt.total_seconds() / 86400
    ok = (o.order_status.eq("delivered") & o.order_delivered_customer_date.notna()
          & o.order_estimated_delivery_date.notna())
    o["eligible"] = ok
    # promised date has no time of day, so compare calendar dates
    o["delay_days"] = (o.order_delivered_customer_date.dt.normalize()
                       - o.order_estimated_delivery_date.dt.normalize()).dt.days.where(ok)
    o["on_time"] = (o.delay_days <= 0).astype(float).where(ok)
    o["delivery_days"] = days(o.order_delivered_customer_date, o.order_purchase_timestamp).where(ok)
    proc = days(o.order_delivered_carrier_date, o.order_purchase_timestamp)
    o["processing_days"] = proc.where(proc >= 0)  # negative = bad timestamps
    o["canceled"] = o.order_status.eq("canceled")
    r = read(raw, "olist_order_reviews_dataset")
    r["review_answer_timestamp"] = pd.to_datetime(r.review_answer_timestamp)
    r = r.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
    return o.merge(r[["order_id", "review_score"]], on="order_id", how="left",
                   validate="one_to_one")


def summarise(g):
    return pd.Series({
        "orders": len(g),
        "eligible_delivered": int(g.eligible.sum()),
        "on_time_pct": g.on_time.mean() * 100,
        "cancel_pct": g.canceled.mean() * 100,
        "delivery_days": g.delivery_days.mean(),
        "delay_days": g.delay_days.mean(),
        "late_only_delay_days": g.delay_days[g.delay_days > 0].mean(),
        "processing_days": g.processing_days.mean(),
        "rating": g.review_score.mean(),
    })


def by(o, dim):
    t = pd.DataFrame([{dim: k, **summarise(g)} for k, g in o.groupby(dim)])
    t["small_sample"] = t.eligible_delivered < MIN_N
    return t.sort_values("on_time_pct")


def main(raw, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    o = build_orders(raw)
    cust = read(raw, "olist_customers_dataset")[["customer_id", "customer_state"]]
    o = o.merge(cust, on="customer_id", how="left", validate="many_to_one")
    o["weekday"] = o.order_purchase_timestamp.dt.day_name()
    items = read(raw, "olist_order_items_dataset")[["order_id", "product_id", "seller_id"]]
    prods = read(raw, "olist_products_dataset")[["product_id", "product_category_name"]]
    trans = read(raw, "product_category_name_translation")
    sellers = read(raw, "olist_sellers_dataset")[["seller_id", "seller_state"]]
    items = (items.merge(prods, on="product_id", how="left")
                  .merge(trans, on="product_category_name", how="left")
                  .merge(sellers, on="seller_id", how="left"))
    items["category"] = (items.product_category_name_english
                         .fillna(items.product_category_name).fillna("unknown"))

    summarise(o).to_frame("value").to_csv(out / "kpi_overall.csv")
    for dim, name in [("customer_state", "kpi_by_customer_state"), ("weekday", "kpi_by_weekday")]:
        by(o, dim).round(2).to_csv(out / f"{name}.csv", index=False)
    # an order counts once in every category / seller state it contains
    for dim in ["category", "seller_state"]:
        j = items[["order_id", dim]].drop_duplicates().merge(o, on="order_id")
        by(j, dim).round(2).to_csv(out / f"kpi_by_{dim}.csv", index=False)
    r = o[o.eligible].copy()
    r["outcome"] = r.on_time.map({1.0: "on_time", 0.0: "late"})
    r.groupby("outcome").review_score.agg(
        reviewed_orders="count", mean_rating="mean",
        pct_1_or_2_star=lambda s: (s.dropna() <= 2).mean() * 100
    ).round(2).to_csv(out / "kpi_rating_comparison.csv")
    o.to_csv(out / "order_level_kpis.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
