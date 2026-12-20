"""Render accessible, dependency-free SVG figures from the published summary tables."""

import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INK, MUTED, LINE, WHITE = "#102f40", "#475f70", "#d5e2e7", "#ffffff"
TEAL, BLUE, ORANGE = "#006c65", "#2858ad", "#b04420"


def data(project, stem):
    with (ROOT / project / "results" / f"{stem}.csv").open() as f:
        return list(csv.DictReader(f))


class Figure:
    def __init__(self, title, description, eyebrow, colour, height):
        self.h = height
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" width="1080" height="{height}" viewBox="0 0 1080 {height}">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            f'<rect width="1080" height="{height}" fill="#f6f9fa"/>',
            '<g font-family="Arial, Helvetica, sans-serif">',
        ]
        self.box(0, 0, 8, height, colour)
        section, sample = eyebrow
        self.text(42, 41, section, 16, colour, 700)
        self.text(1034, 41, sample, 16, colour, 700, "end")
        self.text(42, 87, title, 31, INK, 700)

    def text(self, x, y, txt, size=18, colour=MUTED, weight=400, anchor="start"):
        self.items.append(
            f'<text x="{x}" y="{y}" fill="{colour}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(txt))}</text>'
        )

    def box(self, x, y, w, h, c):
        self.items.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}"/>')

    def dot(self, x, y, c):
        self.items.append(
            f'<circle cx="{x:.2f}" cy="{y}" r="9" fill="{c}" stroke="white" stroke-width="2"/>'
        )

    def interval(self, left, right, x, y, c):
        self.box(left, y - 2, right - left, 4, c)
        for edge in [left, right]:
            self.box(edge - 1, y - 8, 2, 16, c)
        self.dot(x, y, c)

    def finish(self, name, note):
        self.box(42, self.h - 60, 992, 1, LINE)
        self.text(42, self.h - 24, note, 17)
        out = ROOT / "assets"
        out.mkdir(exist_ok=True)
        (out / f"{name}.svg").write_text(
            "\n".join(self.items + ["</g></svg>", ""]), encoding="utf8"
        )


def delivery():
    d = data("delivery", "policy")
    labels = {"count": "Past delays", "volume": "Order volume", "rate": "Delay rate"}
    f = Figure(
        "Which five routes cover the most late orders?",
        "Bars show the share of later delays on each shortlist. Ranking by count wins on reach, while ranking by rate has a higher concentration of delays.",
        ("01 / DELIVERY OPERATIONS", "OLIST / MAY – AUG 2018"),
        TEAL,
        402,
    )
    f.text(42, 138, "Ranked by", 17)
    f.text(235, 138, "Share of all late orders", 17)
    f.text(853, 138, "Late orders", 17, anchor="end")
    f.text(1034, 138, "Within-route rate", 17, anchor="end")
    for i, key in enumerate(labels):
        row = next(r for r in d if r["rule"] == key and r["budget"] == "5")
        shade = TEAL if not i else "#647e90"
        y = 183 + i * 61
        p = float(row["capture"])
        f.text(42, y + 7, labels[key], 21, INK, 700 if not i else 400)
        f.box(235, y - 12, 420, 24, "#e0e8ec")
        f.box(235, y - 12, p * 420, 24, shade)
        f.text(674, y + 7, f"{p:.1%}", 20, shade, 700)
        f.text(853, y + 7, row["late"], 21, INK, 700, "end")
        f.text(1034, y + 7, f"{float(row['late_rate']):.2%}", 21, INK, 400, "end")
    total = sum(int(row["late"]) for row in data("delivery", "monthly"))
    f.finish(
        "delivery",
        f"Each bar uses the same {total:,} late orders. The final column uses only the orders on the five selected routes.",
    )


def brisbane():
    d = data("brisbane", "comparison")
    f = Figure(
        "How much does the 9 am model improve on the baseline?",
        "Points show the estimated reduction in weighted errors per 100 days. Lines show 95% paired block bootstrap intervals.",
        ("02 / FIELD PLANNING", "BRISBANE / JAN 2015 – JUN 2017"),
        BLUE,
        465,
    )
    f.text(42, 133, "Cost of a miss", 17)
    f.text(245, 133, "Fewer penalty units per 100 days", 17)
    f.text(1034, 133, "Estimate  [95% interval]", 17, anchor="end")

    def scale(n):
        return 245 + 13 * n

    for tick in [0, 10, 20, 30, 40]:
        f.box(scale(tick), 155, 1, 194, LINE if tick else MUTED)
        f.text(scale(tick), 376, str(tick), 16, anchor="middle")
    for i, r in enumerate(d):
        lo, hi, x = [float(r[k]) for k in ["low", "high", "units_avoided_per_100"]]
        y = 177 + 50 * i
        strong = int(r["miss_cost"]) == 4
        shade = BLUE if strong else "#557382"
        f.text(42, y + 7, r["miss_cost"] + "× false alarm", 20, INK, 700 if strong else 400)
        f.interval(scale(lo), scale(hi), scale(x), y, shade)
        f.text(
            1034, y + 7, f"{x:.1f}   [{lo:.1f}, {hi:.1f}]", 20, shade, 700 if strong else 400, "end"
        )
    f.finish(
        "brisbane",
        "Each false alarm costs one unit. A positive result favours logistic regression. The intervals use 14-day blocks.",
    )


def retention():
    d = data("retention", "effects")
    f = Figure(
        "Did more players return after moving the gate?",
        "Both estimates favour level 30. The day-seven interval lies below zero. Day one's interval crosses zero.",
        ("03 / PRODUCT EXPERIMENT", "COOKIE CATS / 90,189 PLAYERS"),
        ORANGE,
        377,
    )
    f.text(42, 135, "Retention", 17)
    f.text(193, 135, "Level 40 minus level 30, percentage points", 17)
    f.text(1034, 135, "Estimate  [95% interval]", 17, anchor="end")

    def scale(n):
        return 625 + 288 * n

    for tick in [-1.5, -1, -0.5, 0, 0.5]:
        f.box(scale(tick), 154, 2 if tick == 0 else 1, 107, MUTED if tick == 0 else LINE)
        f.text(scale(tick), 289, f"{tick:g}", 16, anchor="middle")
    for i, r in enumerate(d):
        y = 182 + 56 * i
        lo, hi, x = [float(r[k]) * 100 for k in ["lower95", "upper95", "diff"]]
        shade = ORANGE if not i else "#567584"
        f.text(42, y + 7, "Day " + r["metric"][-1], 21, INK, 700 if not i else 400)
        f.interval(scale(lo), scale(hi), scale(x), y, shade)
        f.text(
            1034, y + 7, f"{x:.2f}   [{lo:.2f}, {hi:.2f}]", 20, shade, 700 if not i else 400, "end"
        )
    f.finish(
        "retention",
        "Zero means equal retention. Confirm the intended allocation and event logging before a rollout decision.",
    )


if __name__ == "__main__":
    delivery()
    brisbane()
    retention()
