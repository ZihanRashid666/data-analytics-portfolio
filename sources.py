"""Download the public Kaggle files on request. Read only named, verified CSVs."""

from hashlib import sha256
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SOURCES = {
    "delivery": "olistbr/brazilian-ecommerce",
    "brisbane": "jsphyg/weather-dataset-rattle-package",
    "retention": "yufengsui/mobile-games-ab-testing",
}
# Hash CSV bytes instead of the outer ZIP, whose timestamps can change.
HASHES = {
    "cookie_cats.csv": "9f53027065840672e77303281289988371d4a6b67c7dcd3bd4e6306a2a263dc8",
    "weatherAUS.csv": "573fd715cd69fcacc4df32024d823b450ae3edaae7e8ff2eeb623adbed424014",
    "olist_customers_dataset.csv": "983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2",
    "olist_order_items_dataset.csv": "0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279",
    "olist_orders_dataset.csv": "8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf",
    "olist_sellers_dataset.csv": "1f643d2b950373b85735e7794b20986f528d7a000432e7c6f9bcbb44d0846a0e",
}


def archive(project):
    return DATA / (SOURCES[project].split("/")[1] + ".zip")


def verify(z, name):
    with z.open(name) as file:
        digest = sha256(file.read()).hexdigest()
    if digest != HASHES[name]:
        raise ValueError(f"Source changed: review {name} before updating its checksum.")


def get_data(project):
    DATA.mkdir(exist_ok=True)
    destination = archive(project)
    if destination.exists():
        return
    url = "https://www.kaggle.com/api/v1/datasets/download/" + SOURCES[project]
    with NamedTemporaryFile(dir=DATA, delete=False) as f:
        temp = Path(f.name)
    try:
        req = Request(url, headers={"User-Agent": "analytics-portfolio/1.0"})
        with urlopen(req, timeout=90) as response, temp.open("wb") as out:
            copyfileobj(response, out)
        with ZipFile(temp) as z:
            expected = {"delivery": "olist_", "retention": "cookie_", "brisbane": "weather"}[
                project
            ]
            for name in HASHES:
                if name.startswith(expected):
                    verify(z, name)
        temp.replace(destination)
    finally:
        temp.unlink(missing_ok=True)


def read(project, name, **kwargs):
    with ZipFile(archive(project)) as z:
        verify(z, name)
        with z.open(name) as file:
            return pd.read_csv(file, **kwargs)


def export(folder, name, rows):
    dest = ROOT / folder / "results"
    dest.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(
        dest / f"{name}.csv", index=False, float_format="%.9g", lineterminator="\n"
    )
