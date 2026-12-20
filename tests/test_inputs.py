"""Optional cross-checks on the original Kaggle files when the ZIPs are available."""

import unittest

import pandas as pd

from sources import ROOT, archive, read


class Inputs(unittest.TestCase):
    @unittest.skipUnless(archive("delivery").exists(), "download Olist for raw-data audit")
    def test_sql_rankings_against_pandas(self):
        def source(table):
            return read("delivery", f"olist_{table}_dataset.csv")

        items = source("order_items")
        seller = source("sellers").set_index("seller_id").seller_state
        buyer = source("customers").set_index("customer_id").customer_state
        by_order = items.seller_id.map(seller).groupby(items.order_id)
        single_state = by_order.first()[by_order.nunique().eq(1)]
        df = source("orders")
        df["lane"] = df.order_id.map(single_state) + "-" + df.customer_id.map(buyer)
        df["date"] = df.order_delivered_customer_date.str[:10]
        df["late"] = df.date > df.order_estimated_delivery_date.str[:10]
        df = df[df.order_status.eq("delivered") & df.date.between("2017-01-01", "2018-08-31")]
        df = df.dropna(subset=["lane"])
        history = df.date < "2018-05-01"
        counts = df[history].groupby("lane").late.agg(["size", "sum", "mean"]).query("size >= 100")
        future = df[~history]
        self.assertEqual(len(future), 27904)
        self.assertEqual(future.late.sum(), 1528)
        for column, expected in [("size", 780), ("sum", 841), ("mean", 207)]:
            chosen = counts.nlargest(5, column).index
            self.assertEqual(future.loc[future.lane.isin(chosen), "late"].sum(), expected)

    @unittest.skipUnless(archive("brisbane").exists(), "download weather file for label audit")
    def test_next_day_is_strictly_over_one_mm(self):
        df = read("brisbane", "weatherAUS.csv", parse_dates=["Date"]).query(
            "Location == 'Brisbane'"
        )
        x = df.set_index("Date").asfreq("D")
        rain = x.Rainfall.shift(-1)
        idx = x.RainTomorrow.notna() & rain.notna()
        self.assertEqual(idx.sum(), 3157)
        self.assertTrue((x.RainTomorrow[idx].eq("Yes") == rain[idx].gt(1)).all())
        self.assertEqual(rain[idx].eq(1).sum(), 33)

    @unittest.skipUnless(archive("retention").exists(), "download test data for retention audit")
    def test_all_users_kept(self):
        df = read("retention", "cookie_cats.csv")
        users = pd.crosstab(df.version, df.retention_7)
        groups = pd.read_csv(ROOT / "retention/results/groups.csv").set_index("version")
        self.assertEqual(df.userid.nunique(), 90189)
        self.assertEqual(users[True].to_dict(), groups.d7.to_dict())
        self.assertEqual(users.sum(axis=1).to_dict(), groups.players.to_dict())
