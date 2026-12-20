"""Independently reconcile each notebook's CSV with an in-memory SQLite query."""

import argparse
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parent
PROJECTS = {
    "games": (
        "videogamesales",
        "vgsales.csv",
        "games_regions",
        "Market",
        "e2076095ffcae2a92dbc6de6ecbd54455ee034bb38da550b2dc385e9265d4ebe",
    ),
    "movies": (
        "movies",
        "movies.csv",
        "movies_genres",
        "genre",
        "addcc5390a8ebca83ff24f8b8de9341ca21ed8572931fd0a055b7c212d21e142",
    ),
    "music": (
        "spotifys-worldwide-daily-song-ranking",
        "data.csv",
        "music_monthly",
        "month",
        "c527b50e55cdbce4743aef46bea1f1cc83a1d29451df6ecc61a9d1a7c09359d2",
    ),
}


def archive(study):
    return ROOT / "data" / (PROJECTS[study][0] + ".zip")


def check_csv(file, digest):
    h = sha256()
    for block in iter(lambda: file.read(1024 * 1024), b""):
        h.update(block)
    if h.hexdigest() != digest:
        raise ValueError(
            "The Kaggle extract changed. Review its contents before comparing outputs."
        )


def load(db, study):
    _, member, _, _, digest = PROJECTS[study]
    with ZipFile(archive(study)) as z:
        with z.open(member) as data:
            check_csv(data, digest)
        with z.open(member) as data:
            if study != "music":
                pd.read_csv(data).to_sql(study, db, index=False)
                return
            # Keep just the two charts in memory. SQL performs the year and rank filters.
            cols = ["Date", "Position", "URL", "Region", "Streams"]
            for chunk in pd.read_csv(data, usecols=cols, chunksize=100_000):
                subset = chunk[chunk.Region.isin(["au", "global"])]
                if not subset.empty:
                    subset.to_sql("charts", db, index=False, if_exists="append")
            db.execute("CREATE INDEX lookup ON charts(Region, Date, URL, Position)")


def verify(study):
    if not archive(study).exists():
        raise FileNotFoundError(
            f"Run the {study} notebook first. Missing {archive(study).name}"
        )
    _, _, export, key, _ = PROJECTS[study]
    sql = (ROOT / "sql" / (study + ".sql")).read_text(encoding="utf-8")
    with closing(sqlite3.connect(":memory:")) as db:
        load(db, study)
        actual = pd.read_sql_query(sql, db).set_index(key).sort_index()
    expected = (
        pd.read_csv(ROOT / "results" / (export + ".csv")).set_index(key).sort_index()
    )
    pd.testing.assert_frame_equal(
        actual, expected, check_dtype=False, atol=0.000001, rtol=0
    )
    print(f"{study}: verified {len(actual)} rows of {export}.csv with SQLite.")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", nargs="?", choices=["all", *PROJECTS], default="all")
    request = parser.parse_args().study
    for project in PROJECTS if request == "all" else [request]:
        verify(project)
