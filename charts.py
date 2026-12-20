"""Render accessible, dependency-free SVG figures from the published summary tables."""

import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INK, MUTED, LINE, WHITE = "#102f40", "#475f70", "#d5e2e7", "#ffffff"
TEAL, BLUE, ORANGE = "#006c65", "#2858ad", "#b04420"


def data(stem):
    with (ROOT / "results" / f"{stem}.csv").open(encoding="utf-8") as f:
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
        self.items.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}"/>'
        )

    def finish(self, name, note):
        self.box(42, self.h - 60, 992, 1, LINE)
        self.text(42, self.h - 24, note, 17)
        out = ROOT / "assets"
        out.mkdir(exist_ok=True)
        (out / f"{name}.svg").write_text(
            "\n".join(self.items + ["</g></svg>", ""]), encoding="utf8"
        )


def games():
    d = data("games_scope")[:3]
    fig = Figure(
        "The sales lead changes when both consoles share the title",
        "Xbox 360 leads with all listed rows and after ambiguous keys are removed. PS3 leads by 9.90 million copies for the same 675 releases.",
        ("01   /   VIDEO GAMES", "PS3 AND XBOX 360    /    RELEASES FROM 2007 TO 2013"),
        BLUE,
        398,
    )
    for x, label in [(42, "Catalogue"), (370, "Xbox 360 leads"), (650, "PS3 leads")]:
        fig.text(x, 142, label, 17, MUTED, 700)
    for x, label in [(915, "Xbox 360"), (1034, "PS3")]:
        fig.text(x, 142, label, 17, MUTED, 700, "end")
    centre = 540
    for j, (row, name) in enumerate(
        zip(d, ["All listed releases", "Unique keys only", "675 matched releases"])
    ):
        y = 185 + 61 * j
        gap = float(row["Gap_m"])
        length = gap * 19.5
        tone = BLUE if gap > 0 else TEAL
        fig.text(42, y + 6, name, 20, INK, 700 if j == 2 else 400)
        fig.box(centre + min(length, 0), y - 12, abs(length), 24, tone)
        fig.text(
            centre + length + (9 if gap > 0 else -9),
            y + 6,
            f"{abs(gap):.2f}m",
            19,
            tone,
            700,
            "start" if gap > 0 else "end",
        )
        for x, field in [(915, "Xbox_m"), (1034, "PS3_m")]:
            fig.text(x, y + 6, f"{float(row[field]):,.2f}", 20, INK, 400, "end")
    fig.box(centre - 1, 154, 2, 174, INK)
    fig.finish(
        "games",
        "Millions of copies. The last row compares games with the same title and release year on both platforms.",
    )


def movies():
    d = sorted(
        [r for r in data("movies_genres") if int(r["complete"]) >= 50],
        key=lambda r: float(r["total_gross"]),
        reverse=True,
    )
    fig = Figure(
        "Three ways to rank the same eight movie genres",
        "Action leads in total gross, animation in median gross and horror in median gross divided by production budget.",
        ("02   /   MOVIES", "MOVIE INDUSTRY    /    2010–2019"),
        ORANGE,
        572,
    )
    fig.text(42, 137, "Genre", 17, MUTED, 700)
    fig.text(244, 137, "Films", 17, MUTED, 700, "end")
    for i, r in enumerate(d):
        y = 178 + 43 * i
        if i % 2 == 0:
            fig.box(35, y - 22, 1010, 41, "#EBF1F4")
        fig.text(42, y + 6, r["genre"], 19, INK, 400)
        fig.text(244, y + 6, r["titles"], 18, MUTED, 400, "end")
    for x, key, div, title, tone in [
        (290, "total_gross", 1e9, "Gross ($bn)", BLUE),
        (550, "median_gross", 1e6, "Median gross ($m)", TEAL),
        (810, "median_x", 1, "Median gross / budget", ORANGE),
    ]:
        fig.text(x, 137, title, 17, MUTED, 700)
        v = [float(r[key]) / div for r in d]
        for i, num in enumerate(v):
            y = 178 + 43 * i
            fig.box(
                x, y - 7, 139 * num / max(v), 14, tone if num == max(v) else "#9DB2BE"
            )
            label = f"{num:.2f}×" if div == 1 else f"{num:.1f}"
            fig.text(
                x + 217,
                y + 6,
                label,
                19,
                tone if num == max(v) else INK,
                700 if num == max(v) else 400,
                "end",
            )
    fig.finish(
        "movies",
        "Scales differ by column. Gross uses reported values. Multiples use films with a recorded gross and budget.",
    )


def music():
    d = data("music_bands")
    fig = Figure(
        "Where does the global Top 20 miss Australian hits?",
        "Of 1,800 Australian entries at positions 16 to 20, 1,107 were outside the global Top 20 on the same date.",
        ("03   /   MUSIC", "SPOTIFY    /    360 SHARED DATES IN 2017"),
        TEAL,
        453,
    )
    fig.text(42, 139, "Australian rank", 17, MUTED, 700)
    fig.text(245, 139, "Share outside global Top 20", 17, MUTED, 700)
    fig.text(844, 139, "Entries", 17, MUTED, 700, "end")
    fig.text(1034, 139, "Streams", 17, MUTED, 700, "end")
    for j, b in enumerate(sorted({r["band"] for r in d})):
        group = [r for r in d if r["band"] == b]
        n, miss, plays = [
            sum(int(r[k]) for r in group)
            for k in ["entries", "outside_entries", "outside_streams"]
        ]
        y = 186 + j * 57
        tone = TEAL if j == 3 else "#587587"
        fig.text(42, y + 6, b, 21, INK, 700 if j == 3 else 400)
        fig.box(245, y - 11, 396, 22, "#DCE6EB")
        fig.box(245, y - 11, 396 * miss / n, 22, tone)
        fig.text(658, y + 6, f"{miss / n:.1%}", 20, tone, 700)
        fig.text(844, y + 6, f"{miss:,}", 20, INK, 400, "end")
        fig.text(1034, y + 6, f"{plays / 1e6:.2f}m", 20, INK, 400, "end")
    fig.finish(
        "music",
        f"Each band contains {n:,} Australian chart entries. The last two columns count only entries outside the global Top 20.",
    )


if __name__ == "__main__":
    games()
    movies()
    music()
