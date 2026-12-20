"""Generate the Australian Spotify report using only the monthly aggregate export.

The Power Query source is embedded, so refreshing the demo needs no account,
external data connection, raw track record or local source path.
"""

import csv
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "results"
MODEL = ROOT / "SpotifyAU.SemanticModel"
REPORT = ROOT / "SpotifyAU.Report"
DEFINITION = REPORT / "definition"
PAGE_ID = "bd91e81ea83c65cd2001"
BASE = "https://developer.microsoft.com/json-schemas/fabric/"
SCHEMAS = {
    "project": "pbip/pbipProperties/1.0.0",
    "report": "item/report/definition/report/2.1.0",
    "page": "item/report/definition/page/2.0.0",
    "pages": "item/report/definition/pagesMetadata/1.0.0",
    "visual": "item/report/definition/visualContainer/2.1.0",
    "version": "item/report/definition/versionMetadata/1.0.0",
    "pbir": "item/report/definitionProperties/2.0.0",
    "pbism": "item/semanticModel/definitionProperties/1.0.0",
    "platform": "gitIntegration/platformProperties/2.0.0",
}
DIMENSIONS = ["Month", "PositionBand"]
COUNTS = ["Entries", "OutsideEntries", "Streams", "OutsideStreams"]
MEASURES = {
    "Chart entries": ("SUM ( Charts[Entries] )", "#,0"),
    "Outside entries": ("SUM ( Charts[OutsideEntries] )", "#,0"),
    "AU streams": ("SUM ( Charts[Streams] )", "#,0"),
    "Outside streams": ("SUM ( Charts[OutsideStreams] )", "#,0"),
    "Entry gap": ("DIVIDE ( [Outside entries], [Chart entries] )", "0.00%"),
    "Stream gap": ("DIVIDE ( [Outside streams], [AU streams] )", "0.00%"),
}


def save(path, data, kind=None):
    if kind:
        data = {"$schema": BASE + SCHEMAS[kind] + "/schema.json", **data}
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def rows():
    with (SOURCE / "music_bands.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            yield [
                row["month"],
                row["band"],
                int(row["entries"]),
                int(row["outside_entries"]),
                int(row["streams"]),
                int(row["outside_streams"]),
            ]


def build_model():
    save(MODEL / "definition.pbism", {"version": "1.0", "settings": {}}, "pbism")
    columns = [
        {
            "name": k,
            "sourceColumn": k,
            "dataType": "string" if k in DIMENSIONS else "int64",
            "summarizeBy": "none",
            "isHidden": k in COUNTS,
        }
        for k in DIMENSIONS + COUNTS
    ]
    measures = [
        {"name": name, "expression": expr, "formatString": fmt}
        for name, (expr, fmt) in MEASURES.items()
    ]
    data = ["        {" + ", ".join(map(json.dumps, row)) + "}" for row in rows()]
    expression = [
        "let",
        "    Source = #table(",
        "        type table [Month = text, PositionBand = text, Entries = Int64.Type, OutsideEntries = Int64.Type, Streams = Int64.Type, OutsideStreams = Int64.Type],",
        "        {",
        *[line + "," for line in data[:-1]],
        data[-1],
        "        }",
        "    )",
        "in",
        "    Source",
    ]
    table = {
        "name": "Charts",
        "columns": columns,
        "measures": measures,
        "partitions": [
            {
                "name": "Charts",
                "mode": "import",
                "source": {"type": "m", "expression": expression},
            }
        ],
    }
    save(
        MODEL / "model.bim",
        {
            "name": "SpotifyAU",
            "compatibilityLevel": 1567,
            "model": {
                "culture": "en-AU",
                "sourceQueryCulture": "en-AU",
                "defaultPowerBIDataSourceVersion": "powerBI_V3",
                "tables": [table],
            },
        },
    )


def field(k):
    if k not in DIMENSIONS and k not in MEASURES:
        raise KeyError(k)
    return {
        "Column" if k in DIMENSIONS else "Measure": {
            "Expression": {"SourceRef": {"Entity": "Charts"}},
            "Property": k,
        }
    }


def literal(value):
    return {"expr": {"Literal": {"Value": value}}}


def visual(index, typ, title, rect, bindings, sort=None):
    x, y, w, h = rect
    key = f"051b0cdc4133fa11{index:04x}"
    query = {
        "queryState": {
            role: {
                "projections": [
                    {
                        "field": field(name),
                        "queryRef": "Charts." + name,
                        "nativeQueryRef": name,
                    }
                    for name in names
                ]
            }
            for role, names in bindings.items()
        }
    }
    if sort:
        query["sortDefinition"] = {
            "sort": [
                {
                    "field": field(sort),
                    "direction": "Ascending"
                    if sort in ["Month", "PositionBand"]
                    else "Descending",
                }
            ]
        }
    options = {
        "title": [
            {
                "properties": {
                    "show": literal("true"),
                    "text": literal("'" + title + "'"),
                    "fontSize": literal("12D"),
                    "bold": literal("true"),
                    "fontColor": {"solid": {"color": literal("'#123747'")}},
                }
            }
        ]
    }
    save(
        DEFINITION / "pages" / PAGE_ID / "visuals" / key / "visual.json",
        {
            "name": key,
            "position": {
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "z": index * 1000,
                "tabOrder": index,
            },
            "visual": {
                "visualType": typ,
                "query": query,
                "visualContainerObjects": options,
                "drillFilterOtherVisuals": True,
            },
        },
        "visual",
    )


def main():
    save(
        ROOT / "SpotifyAU.pbip",
        {
            "version": "1.0",
            "artifacts": [{"report": {"path": REPORT.name}}],
            "settings": {"enableAutoRecovery": True},
        },
        "project",
    )
    for path, kind in [(MODEL, "SemanticModel"), (REPORT, "Report")]:
        logical = str(
            uuid5(
                NAMESPACE_URL,
                "https://github.com/ZihanRashid666/data-analytics-portfolio/bi/"
                + path.name,
            )
        )
        save(
            path / ".platform",
            {
                "metadata": {"type": kind, "displayName": "SpotifyAU"},
                "config": {"version": "2.0", "logicalId": logical},
            },
            "platform",
        )
    build_model()
    save(
        REPORT / "definition.pbir",
        {
            "version": "4.0",
            "datasetReference": {"byPath": {"path": "../" + MODEL.name}},
        },
        "pbir",
    )
    save(DEFINITION / "version.json", {"version": "2.0.0"}, "version")
    save(DEFINITION / "report.json", {"themeCollection": {}}, "report")
    save(
        DEFINITION / "pages" / "pages.json",
        {"pageOrder": [PAGE_ID], "activePageName": PAGE_ID},
        "pages",
    )
    save(
        DEFINITION / "pages" / PAGE_ID / "page.json",
        {
            "name": PAGE_ID,
            "displayName": "Australia outside the global Top 20, 2017",
            "displayOption": "FitToPage",
            "width": 1280,
            "height": 760,
        },
        "page",
    )
    visual(
        1, "slicer", "Chart month in 2017", (16, 16, 200, 176), {"Values": ["Month"]}
    )
    visual(
        2,
        "slicer",
        "Australian position",
        (225, 16, 235, 176),
        {"Values": ["PositionBand"]},
    )
    for i, metric in enumerate(
        ["Chart entries", "Outside entries", "Entry gap", "Stream gap"]
    ):
        visual(
            3 + i, "card", metric, (470 + 200 * i, 16, 192, 176), {"Values": [metric]}
        )
    visual(
        7,
        "clusteredBarChart",
        "Outside global Top 20 by AU rank",
        (16, 208, 435, 535),
        {"Category": ["PositionBand"], "Y": ["Entry gap", "Stream gap"]},
        "PositionBand",
    )
    visual(
        8,
        "lineChart",
        "Share of Australian Top 20 outside global Top 20",
        (464, 208, 800, 254),
        {"Category": ["Month"], "Y": ["Entry gap", "Stream gap"]},
        "Month",
    )
    visual(
        9,
        "tableEx",
        "Australian chart entries and streams by month",
        (464, 475, 800, 268),
        {
            "Values": [
                "Month",
                "Chart entries",
                "Outside entries",
                "Entry gap",
                "AU streams",
                "Outside streams",
                "Stream gap",
            ]
        },
        "Month",
    )


if __name__ == "__main__":
    main()
