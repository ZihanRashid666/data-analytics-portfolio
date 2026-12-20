"""Offline report checks and optional raw Kaggle cross-checks with SQLite."""

import base64
import json
import unittest
from xml.etree import ElementTree

import numpy as np
import pandas as pd

from audit import ROOT, archive, verify
from bi import build


def read(name, index=None):
    return pd.read_csv(ROOT / "results" / (name + ".csv"), index_col=index)


class Games(unittest.TestCase):
    def test_gap_bridge(self):
        t = read("games_scope", "Scope")
        np.testing.assert_allclose(t.PS3_m - t.Xbox_m, t.Gap_m)
        np.testing.assert_allclose(
            t.loc["Matched titles"] + t.loc["Unmatched clean rows"],
            t.loc["Unambiguous keys"],
        )
        self.assertAlmostEqual(t.loc["As listed", "Gap_m"], -2.60)
        self.assertAlmostEqual(t.loc["Matched titles", "Gap_m"], 9.90)

    def test_market_wins_and_ties(self):
        t = read("games_regions", "Market")
        self.assertTrue(t[["PS3_wins", "Xbox_wins", "Ties"]].sum(axis=1).eq(675).all())
        np.testing.assert_allclose(t.PS3_m - t.Xbox_m, t.Gap_m)
        self.assertEqual(t.loc["Global", "PS3_wins"], 373)

    def test_regional_crossover(self):
        t = read("games_crossover", "North America")
        self.assertEqual(t.to_numpy().sum(), 675)
        self.assertEqual(t.loc["Xbox 360", "PS3"], 298)
        self.assertEqual(t.loc["PS3", "Xbox 360"], 11)
        self.assertEqual(t.loc["Xbox 360"].sum(), 462)
        self.assertEqual(t.PS3.sum(), 449)

    def test_all_genres_sum_to_market(self):
        t = read("games_genres")
        self.assertFalse(t.duplicated(["Genre", "Market"]).any())
        m = read("games_regions", "Market").sort_index()
        sums = t.groupby("Market").sum(numeric_only=True)
        self.assertTrue(sums.Titles.eq(675).all())
        np.testing.assert_allclose(sums[m.columns], m, atol=1e-8)


class Movies(unittest.TestCase):
    def test_title_counts(self):
        t = read("movies_genres")
        self.assertEqual(t.titles.sum(), 2000)
        self.assertEqual(t.reported_gross.sum(), 1992)
        self.assertEqual(t.complete.sum(), 1516)
        self.assertTrue((t.complete <= t.reported_gross).all())
        self.assertTrue((t.count_3x <= t.complete).all())
        self.assertTrue(t.median_x[t.complete.eq(0)].isna().all())

    def test_three_rankings(self):
        t = read("movies_genres", "genre").query("complete>=50")
        self.assertEqual(len(t), 8)
        self.assertEqual(t.total_gross.idxmax(), "Action")
        self.assertEqual(t.median_gross.idxmax(), "Animation")
        self.assertEqual(t.median_x.idxmax(), "Horror")
        self.assertEqual(t.loc["Horror", "count_3x"], 50)
        self.assertEqual(t.loc["Horror", "complete"], 75)

    def test_budget_floor(self):
        t = read("movies_floors")
        counts = t.pivot(index="genre", columns="floor_m", values="size")
        self.assertTrue(counts.diff(axis=1).iloc[:, 1:].le(0).all().all())
        self.assertEqual(counts.loc["Horror"].tolist(), [75, 52, 29])
        self.assertEqual(
            t[t.genre.eq("Horror")]["median"].round(2).tolist(), [7.39, 5.49, 5.33]
        )

    def test_periods(self):
        p = read("movies_periods", "genre")
        self.assertEqual(p.idxmax().tolist(), ["Animation", "Animation"])


class Spotify(unittest.TestCase):
    def test_calendar(self):
        t = read("music_monthly", "month")
        self.assertEqual(len(t), 12)
        self.assertEqual(t.days.sum(), 360)
        self.assertTrue((t.entries == t.days * 20).all())
        self.assertEqual(t.entry_pct.idxmax(), "2017-02")
        self.assertEqual(t.entry_pct.idxmin(), "2017-10")

    def test_weighted_kpis(self):
        t = read("music_monthly")
        self.assertEqual(t.outside_entries.sum(), 2078)
        self.assertEqual(t.streams.sum(), 977274999)
        self.assertEqual(t.outside_streams.sum(), 234877721)
        self.assertAlmostEqual(
            100 * t.outside_streams.sum() / t.streams.sum(), 24.03, 2
        )
        np.testing.assert_allclose(
            t.stream_pct, 100 * t.outside_streams / t.streams, atol=1e-6
        )
        np.testing.assert_allclose(
            t.entry_pct, 100 * t.outside_entries / t.entries, atol=1e-6
        )

    def test_bands(self):
        t = read("music_bands")
        self.assertFalse(t.duplicated(["month", "band"]).any())
        stats = ["entries", "outside_entries", "streams", "outside_streams"]
        pd.testing.assert_frame_equal(
            t.groupby("month")[stats].sum(), read("music_monthly", "month")[stats]
        )
        self.assertEqual(
            t.groupby("band").outside_entries.sum().tolist(), [54, 258, 659, 1107]
        )
        last = t[t.band.eq("16–20")]
        self.assertAlmostEqual(
            100 * last.outside_streams.sum() / last.streams.sum(), 60.82, 2
        )

    def test_depth_comparison(self):
        t = read("music_shortlist", "global_top")
        m = read("music_monthly")
        self.assertEqual(
            t.loc[20, "streams"] + m.outside_streams.sum(), m.streams.sum()
        )
        self.assertEqual(t.loc[20, "entries"] + m.outside_entries.sum(), 7200)
        self.assertTrue(t.streams.is_monotonic_increasing)
        self.assertEqual(t.stream_pct.round(2).tolist(), [75.97, 94.06, 96.96, 98.13])


class Presentation(unittest.TestCase):
    def test_notebooks(self):
        paths = sorted(ROOT.glob("*.ipynb"))
        self.assertEqual(len(paths), 3)
        for path in paths:
            with self.subTest(path=path.name):
                doc = json.loads(path.read_text(encoding="utf8"))
                self.assertEqual(doc["metadata"]["kernelspec"]["language"], "python")
                cells = [c for c in doc["cells"] if c["cell_type"] == "code"]
                self.assertEqual(
                    [c["execution_count"] for c in cells],
                    list(range(1, len(cells) + 1)),
                )
                pictures = 0
                for c in cells:
                    compile("".join(c["source"]), path.name, "exec")
                    for out in c["outputs"]:
                        self.assertNotEqual(out["output_type"], "error")
                        if "image/png" in out.get("data", {}):
                            image = base64.b64decode(out["data"]["image/png"])
                            self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))
                            pictures += 1
                self.assertGreaterEqual(pictures, 2)

    def test_readme_figures(self):
        for name in ["games", "movies", "music"]:
            svg = ElementTree.parse(ROOT / "assets" / f"{name}.svg")
            self.assertIsNotNone(svg.find("{*}title"))
            self.assertIsNotNone(svg.find("{*}desc"))
            self.assertIsNone(svg.find(".//{*}script"))

    def test_model_records(self):
        model = json.loads((build.MODEL / "model.bim").read_text(encoding="utf-8"))[
            "model"
        ]
        table = model["tables"][0]
        lines = table["partitions"][0]["source"]["expression"]
        entries = [
            json.loads("[" + line.strip().strip(",")[1:-1] + "]")
            for line in lines
            if line.strip().startswith('{"')
        ]
        self.assertEqual(len(entries), 48)
        self.assertEqual(entries, list(build.rows()))
        self.assertEqual(sum(r[5] for r in entries), 234877721)
        self.assertEqual(len(table["measures"]), 6)

    def test_report_layout(self):
        visuals = list(build.DEFINITION.rglob("visual.json"))
        self.assertEqual(len(visuals), 9)
        boxes = []
        for path in visuals:
            item = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(item["name"], path.parent.name)
            for binding in item["visual"]["query"]["queryState"].values():
                for proj in binding["projections"]:
                    self.assertEqual(build.field(proj["nativeQueryRef"]), proj["field"])
            p = item["position"]
            left, top = p["x"], p["y"]
            right, bottom = left + p["width"], top + p["height"]
            self.assertTrue(0 <= left < right <= 1280 and 0 <= top < bottom <= 760)
            for x1, y1, x2, y2 in boxes:
                self.assertTrue(right <= x1 or x2 <= left or bottom <= y1 or y2 <= top)
            boxes.append((left, top, right, bottom))


class IndependentSQL(unittest.TestCase):
    @unittest.skipUnless(archive("games").exists(), "Run the games notebook first")
    def test_games_sql(self):
        verify("games")

    @unittest.skipUnless(archive("movies").exists(), "Run the movies notebook first")
    def test_movies_sql(self):
        verify("movies")

    @unittest.skipUnless(archive("music").exists(), "Run the music notebook first")
    def test_music_sql(self):
        verify("music")


if __name__ == "__main__":
    unittest.main()
