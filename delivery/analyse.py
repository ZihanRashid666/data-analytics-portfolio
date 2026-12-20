"""Backtest three ways to allocate a fixed number of route reviews."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from sources import export, read

COLUMNS = {
    "orders": "order_id customer_id order_status order_purchase_timestamp order_delivered_customer_date order_estimated_delivery_date",
    "customers": "customer_id customer_state",
    "sellers": "seller_id seller_state",
    "order_items": "order_id order_item_id seller_id",
}


def build(db):
    for table, fields in COLUMNS.items():
        frame = read("delivery", f"olist_{table}_dataset.csv", usecols=fields.split())
        if table == "order_items":
            table = "items"
        key = ["order_id", "order_item_id"] if table == "items" else [fields.split()[0]]
        if frame[key].isna().any().any() or frame.duplicated(key).any():
            raise ValueError(f"Invalid source key in {table}")
        frame.to_sql(table, db, index=False, if_exists="fail")
        db.execute(f"CREATE UNIQUE INDEX {table}_key ON {table}({','.join(key)})")
    if db.execute(
        "SELECT COUNT(*) FROM items LEFT JOIN sellers USING(seller_id) WHERE seller_state IS NULL"
    ).fetchone()[0]:
        raise ValueError("Unmapped seller")
    db.executescript(Path(__file__).with_name("lanes.sql").read_text(encoding="utf8"))


def score(ranks, outcomes, budgets=(1, 3, 5, 10)):
    total = outcomes.late.sum()
    if not total or len(ranks) < max(budgets):
        raise ValueError("Insufficient lanes or late orders for the review budget")
    rows = []
    for k in budgets:
        for rule in ("count", "rate", "volume"):
            selected = ranks.loc[ranks[rule + "_rank"] <= k, "lane"]
            sample = outcomes[outcomes.lane.isin(selected)]
            n, late, severe = sample[["orders", "late", "week_late"]].sum()
            rows.append(
                dict(
                    budget=k,
                    rule=rule,
                    orders=n,
                    late=late,
                    week_late=severe,
                    capture=late / total,
                    late_rate=late / n if n else None,
                )
            )
    return pd.DataFrame(rows)


def main():
    with closing(sqlite3.connect(":memory:")) as db:
        build(db)
        audit = pd.read_sql_query(
            """
            SELECT cohort, COUNT(*) AS orders, SUM(COALESCE(lines,0)) AS item_rows
            FROM classified GROUP BY cohort ORDER BY cohort""",
            db,
        )
        n = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        if (
            n != audit.orders.sum()
            or n != db.execute("SELECT COUNT(DISTINCT order_id) FROM classified").fetchone()[0]
        ):
            raise ValueError("Lost or multiplied orders")
        ranks = pd.read_sql_query("SELECT * FROM ranks ORDER BY count_rank", db)
        outcomes = pd.read_sql_query("SELECT * FROM outcomes ORDER BY month, lane", db)
    results = score(ranks, outcomes)
    # Preserve key lanes for a drilldown. Pool the tail once per month for a complete denominator.
    top = ranks.loc[ranks.filter(regex="_rank$").min(axis=1) <= 10, "lane"]
    outcomes.loc[~outcomes.lane.isin(top), "lane"] = "Other lanes"
    monthly = outcomes.groupby(["month", "lane"], as_index=False).sum()
    for name, frame in [
        ("audit", audit),
        ("history", ranks),
        ("monthly", monthly),
        ("policy", results),
    ]:
        export("delivery", name, frame)
    print(
        audit.to_string(index=False), results[results.budget == 5].to_string(index=False), sep="\n"
    )


if __name__ == "__main__":
    main()
