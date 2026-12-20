"""Compare two 9 am planning rules for the rainfall window ending next morning."""

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from sources import export, read

# Exclude daily highs, sunshine, maximum gusts and all 3 pm information.
FEATURES = [
    "Rainfall",
    "Temp9am",
    "Humidity9am",
    "Pressure9am",
    "Cloud9am",
    "WindSpeed9am",
    "sin_month",
    "cos_month",
]
RATIOS = [1, 2, 4, 8]


def prepare():
    df = read("brisbane", "weatherAUS.csv", parse_dates=["Date"])
    df = df[df.Location == "Brisbane"].set_index("Date").sort_index().copy()
    if not df.index.is_unique or not set(df.RainTomorrow.dropna()) <= {"Yes", "No"}:
        raise ValueError("Invalid day or label")
    # Verify the label against the next calendar day, never the next non-missing row.
    following = df.Rainfall.shift(-1, freq="D").reindex(df.index)
    known = following.notna() & df.RainTomorrow.notna()
    if not (following[known].gt(1) == df.loc[known, "RainTomorrow"].eq("Yes")).all():
        raise ValueError("Target disagrees with next morning's observation")
    df["y"] = df.RainTomorrow.map({"Yes": 1, "No": 0})
    phase = 2 * np.pi * (df.index.month - 1) / 12
    df["sin_month"], df["cos_month"] = np.sin(phase), np.cos(phase)
    df["month"] = df.index.month
    df["wet"] = df.Rainfall.gt(1).astype(int).where(df.Rainfall.notna(), -1)
    df["split"] = np.select(
        [
            df.y.isna(),
            df.index.isin(pd.to_datetime(["2012-12-31", "2014-12-31"])),
            df.index < "2013-01-01",
            df.index < "2015-01-01",
        ],
        ["no label", "boundary", "training", "validation"],
        default="test",
    )
    audit = df.groupby("split", as_index=False).agg(days=("split", "size"), rain=("y", "sum"))
    audit["label_pairs_checked"] = audit.split.map(known.groupby(df.split).sum())
    export("brisbane", "audit", audit)
    return [df[df.split == label].copy() for label in ("training", "validation", "test")]


def seasonal(train, sample):
    """Smoothed chance of rain by month and whether the preceding 24h were wet."""
    by_month = train.groupby("month").y.mean()
    by_pair = train.groupby(["month", "wet"]).y.agg(["sum", "count"])
    rates = (by_pair["sum"] + 10 * by_pair.index.get_level_values(0).map(by_month)) / (
        by_pair["count"] + 10
    )
    keys = pd.MultiIndex.from_frame(sample[["month", "wet"]])
    return np.where(
        keys.isin(rates.index), rates.reindex(keys).values, sample.month.map(by_month).values
    )


def loss(y, scores, cut, ratio):
    """One unit per false alarm, ratio units per missed wet window, zero otherwise."""
    return np.where(scores >= cut, 1 - y, ratio * y)


def tune(y, p, ratio):
    # Freeze on validation only. In a tie, use the higher cutoff (fewer calls).
    return min(np.arange(101) / 100, key=lambda t: (loss(y, p, t, ratio).sum(), -t))


def intervals(y, scores, base_scores, cutoff, base_cutoff, ratio, dates):
    # Resample paired calendar fortnights to retain some within-spell dependence.
    delta = loss(y, base_scores, base_cutoff, ratio) - loss(y, scores, cutoff, ratio)
    blocks = pd.Series(delta).groupby((dates - dates.min()).days // 14).agg(["sum", "size"])
    idx = np.random.default_rng(42).integers(0, len(blocks), size=(5000, len(blocks)))
    diffs = blocks["sum"].to_numpy()[idx].sum(1) / blocks["size"].to_numpy()[idx].sum(1)
    return np.quantile(diffs * 100, [0.025, 0.975])


def main():
    train, valid, test = prepare()
    model = make_pipeline(
        SimpleImputer(strategy="median", add_indicator=True),
        StandardScaler(),
        LogisticRegression(C=1.0, max_iter=1000, solver="lbfgs"),
    )
    model.fit(train[FEATURES], train.y)
    forecasts = {
        "seasonal": [seasonal(train, frame) for frame in (valid, test)],
        "logistic": [model.predict_proba(frame[FEATURES])[:, 1] for frame in (valid, test)],
    }
    y, v = test.y.to_numpy(dtype=int), valid.y.to_numpy(dtype=int)
    metrics, policies, bins, contrasts = [], [], [], []
    for name, (vp, p) in forecasts.items():
        metrics.append(
            dict(
                model=name,
                days=len(y),
                rain=int(y.sum()),
                brier=brier_score_loss(y, p),
                roc_auc=roc_auc_score(y, p),
                average_precision=average_precision_score(y, p),
            )
        )
        for left in np.arange(5) / 5:
            inside = (p >= left) & (p < (round(left + 0.2, 2) if left < 0.8 else 1.01))
            if inside.any():
                bins.append(
                    dict(
                        model=name,
                        lower=left,
                        n=inside.sum(),
                        predicted=p[inside].mean(),
                        actual=y[inside].mean(),
                    )
                )
    for r in RATIOS:
        cuts = {}
        for name, (vp, p) in forecasts.items():
            cuts[name] = t = tune(v, vp, r)
            tp, fp = int(y[p >= t].sum()), int((1 - y)[p >= t].sum())
            fn = int(y.sum() - tp)
            policies.append(
                dict(
                    model=name,
                    miss_cost=r,
                    threshold=t,
                    hits=tp,
                    false_alarms=fp,
                    misses=fn,
                    correct_dry=len(y) - tp - fp - fn,
                    units=fp + r * fn,
                    precision=tp / (tp + fp) if tp + fp else None,
                    recall=tp / y.sum(),
                )
            )
        lo, hi = intervals(
            y,
            forecasts["logistic"][1],
            forecasts["seasonal"][1],
            cuts["logistic"],
            cuts["seasonal"],
            r,
            test.index,
        )
        contrasts.append(
            dict(
                miss_cost=r,
                units_avoided_per_100=100
                * (policies[-2]["units"] - policies[-1]["units"])
                / len(y),
                low=lo,
                high=hi,
            )
        )
    for name, rows in [
        ("scores", metrics),
        ("calibration", bins),
        ("policies", policies),
        ("comparison", contrasts),
    ]:
        export("brisbane", name, rows)
    print(pd.DataFrame(metrics).to_string(index=False))
    print(pd.DataFrame(policies).to_string(index=False))


if __name__ == "__main__":
    main()
