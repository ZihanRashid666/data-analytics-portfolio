"""Offline reconciliation and behaviour tests. No network or Kaggle account required."""

import json
import unittest
from xml.etree import ElementTree

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from bi import build
from brisbane import analyse as weather
from delivery.analyse import score
from retention.analyse import check, contrast
from sources import ROOT


def result(project, name):
    return pd.read_csv(ROOT / project / "results" / f"{name}.csv")


class Delivery(unittest.TestCase):
    def setUp(self):
        self.months = result("delivery", "monthly")
        self.ranks = result("delivery", "history")

    def test_funnel_and_holdout(self):
        audit = result("delivery", "audit").set_index("cohort")
        self.assertEqual(audit.orders.sum(), 99441)
        self.assertEqual(audit.item_rows.sum(), 112650)
        self.assertEqual(audit.loc["evaluation", "orders"], self.months.orders.sum())
        self.assertEqual(self.months.late.sum(), 1528)
        self.assertTrue((self.months.week_late <= self.months.late).all())
        self.assertTrue((self.months.late <= self.months.orders).all())

    def test_fixed_reviews(self):
        actual = score(self.ranks, self.months)
        pd.testing.assert_frame_equal(actual, result("delivery", "policy"), atol=1e-8)
        self.assertEqual(actual.query("budget == 5").late.tolist(), [841, 207, 780])
        self.assertTrue((self.ranks.orders >= 100).all())

    def test_distinct_ranks(self):
        for key in ["count_rank", "rate_rank", "volume_rank"]:
            self.assertEqual(set(self.ranks[key]), set(range(1, len(self.ranks) + 1)))

    def test_pbi_data_matches_export(self):
        model = json.loads((build.MODEL / "model.bim").read_text())["model"]
        table = model["tables"][0]
        lines = table["partitions"][0]["source"]["expression"]
        values = [
            json.loads("[" + line.strip().strip(",")[1:-1] + "]")
            for line in lines
            if line.strip().startswith('{"')
        ]
        self.assertEqual(values, list(build.rows()))
        self.assertEqual(sum(r[4] for r in values if r[2].startswith("Top")), 841)
        self.assertEqual(sum(r[3] for r in values), 27904)
        self.assertEqual(sum(r[5] for r in values), 705)

    def test_pbi_fields_and_layout(self):
        visuals = list(build.DEFINITION.rglob("visual.json"))
        self.assertEqual(len(visuals), 9)
        rectangles = []
        for path in visuals:
            item = json.loads(path.read_text())
            self.assertEqual(item["name"], path.parent.name)
            for binding in item["visual"]["query"]["queryState"].values():
                for proj in binding["projections"]:
                    self.assertEqual(build.field(proj["nativeQueryRef"]), proj["field"])
            p = item["position"]
            left, top = p["x"], p["y"]
            right, bottom = left + p["width"], top + p["height"]
            self.assertTrue(0 <= left < right <= 1280 and 0 <= top < bottom <= 760)
            for x1, y1, x2, y2 in rectangles:
                self.assertTrue(right <= x1 or x2 <= left or bottom <= y1 or y2 <= top)
            rectangles.append((left, top, right, bottom))


class Brisbane(unittest.TestCase):
    def test_morning_features(self):
        allowed = {
            "Rainfall",
            "sin_month",
            "cos_month",
            "Temp9am",
            "Cloud9am",
            "Humidity9am",
            "Pressure9am",
            "WindSpeed9am",
        }
        self.assertEqual(set(weather.FEATURES), allowed)

    def test_counts_and_losses(self):
        a = result("brisbane", "audit")
        self.assertEqual(a.days.sum(), 3193)
        self.assertEqual(a.label_pairs_checked.sum(), 3157)
        for row in result("brisbane", "policies").itertuples():
            self.assertEqual(row.hits + row.misses, 188)
            self.assertEqual(row.false_alarms + row.correct_dry, 704)
            self.assertEqual(row.miss_cost * row.misses + row.false_alarms, row.units)
            self.assertAlmostEqual(row.hits / 188, row.recall)
        self.assertEqual(
            result("brisbane", "policies").query("miss_cost == 4").units.tolist(), [592, 418]
        )

    def test_threshold_tie_break(self):
        y = np.array([0, 1])
        p = np.array([0.15, 0.8])
        self.assertEqual(weather.tune(y, p, 2), 0.8)
        self.assertEqual(weather.loss(y, p, 0.8, 2).sum(), 0)

    def test_bins_reconcile(self):
        for _, data in result("brisbane", "calibration").groupby("model"):
            self.assertEqual(data.n.sum(), 892)
            self.assertAlmostEqual((data.n * data.actual).sum(), 188, places=5)


class Retention(unittest.TestCase):
    def test_groups_and_effects(self):
        data = result("retention", "groups")
        self.assertEqual(data.players.sum(), 90189)
        for row in result("retention", "effects").itertuples():
            a, b = data[row.metric] / data.players
            self.assertAlmostEqual(b - a, row.diff)
            self.assertLess(row.lower975, row.lower95)
            self.assertGreater(row.upper975, row.upper95)
            self.assertEqual(row.upper95 < 0, row.metric == "d7")

    def test_assignment_and_tipping_point(self):
        a = result("retention", "allocation")
        p = binomtest(44700, n=90189, p=0.5).pvalue
        self.assertAlmostEqual(p, a.loc[a.assumed_gate40_share == 0.5, "two_sided_p"].item())
        sens = result("retention", "sensitivity").set_index("extra_gate40_players")
        self.assertLess(sens.loc[460, "all_returned_gap"], 0)
        self.assertGreater(sens.loc[461, "all_returned_gap"], 0)

    def test_sign_symmetry(self):
        diff, lo, hi = contrast(7, 100, 12, 125)
        np.testing.assert_allclose(contrast(12, 125, 7, 100), [-diff, -hi, -lo])

    def test_duplicate_players_rejected(self):
        with self.assertRaisesRegex(ValueError, "exactly once"):
            check(pd.DataFrame({"userid": [1, 1]}))


class Figures(unittest.TestCase):
    def test_accessible_charts(self):
        for key in ["delivery", "brisbane", "retention"]:
            fig = ElementTree.parse(ROOT / "assets" / f"{key}.svg")
            self.assertIsNotNone(fig.find("{*}title"))
            self.assertIsNotNone(fig.find("{*}desc"))
            self.assertIsNone(fig.find(".//{*}script"))


if __name__ == "__main__":
    unittest.main()
