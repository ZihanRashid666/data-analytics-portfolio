"""Reconstruct a gate-position test and check the assumptions behind a rollout."""

from math import ceil, sqrt

import pandas as pd
from scipy.stats import binomtest, norm

from sources import export, read

ARMS = ["gate_30", "gate_40"]
OUTCOMES = ["retention_7", "retention_1"]


def check(df):
    if df.userid.isna().any() or not df.userid.is_unique:
        raise ValueError("A player must appear exactly once")
    if set(df.version) != set(ARMS) or df[OUTCOMES].isna().any().any():
        raise ValueError("Missing arm or outcome")
    if not all(pd.api.types.is_bool_dtype(df[c]) for c in OUTCOMES):
        raise ValueError("Retention must be Boolean")


def wilson(k, n, z):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    width = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - width, centre + width


def contrast(a, n, b, m, level=0.95):
    """Newcombe hybrid score interval for two independent proportions, B minus A."""
    z = norm.ppf((1 + level) / 2)
    la, ua = wilson(a, n, z)
    lb, ub = wilson(b, m, z)
    pa, pb = a / n, b / m
    d = pb - pa
    return d, d - sqrt((pb - lb) ** 2 + (ua - pa) ** 2), d + sqrt((ub - pb) ** 2 + (pa - la) ** 2)


def main():
    df = read("retention", "cookie_cats.csv")
    check(df)
    # Keep all assigned players, including zero rounds. Play count is post-assignment.
    arms = df.groupby("version").agg(
        players=("userid", "size"),
        d7=("retention_7", "sum"),
        d1=("retention_1", "sum"),
        zero_rounds=("sum_gamerounds", lambda x: (x == 0).sum()),
    )
    arms = arms.loc[ARMS]
    n, m = map(int, arms.players)
    results = []
    for outcome in ["d7", "d1"]:
        a, b = map(int, arms[outcome])
        diff, lo, hi = contrast(a, n, b, m)
        _, adj_lo, adj_hi = contrast(a, n, b, m, 0.975)
        results.append(
            dict(
                metric=outcome,
                gate30=a / n,
                gate40=b / m,
                diff=diff,
                lower95=lo,
                upper95=hi,
                lower975=adj_lo,
                upper975=adj_hi,
                change_per_10000=round(10000 * diff),
            )
        )
    # Assignment target is undocumented. Test several hypotheses, not an assumed fact.
    checks = [
        dict(
            assumed_gate40_share=q,
            observed_gate40_share=m / (m + n),
            two_sided_p=binomtest(m, m + n, q).pvalue,
        )
        for q in [0.49, 0.495, 0.5, 0.505, 0.51]
    ]
    # Stress test: what if unobserved gate-40 players ALL returned on day 7?
    # This is a separate missingness scenario, not a correction for unequal allocation.
    a, b = map(int, arms.d7)
    tipping = ceil((m * a - n * b) / (n - a))
    stress = []
    for k in sorted({0, 100, 250, tipping - 1, tipping, 750}):
        stress.append(
            dict(
                extra_gate40_players=k,
                all_returned_gap=(b + k) / (m + k) - a / n,
                none_returned_gap=b / (m + k) - a / n,
            )
        )
    export("retention", "groups", arms.reset_index())
    export("retention", "effects", results)
    export("retention", "allocation", checks)
    export("retention", "sensitivity", stress)
    print(arms, pd.DataFrame(results).to_string(index=False), sep="\n")


if __name__ == "__main__":
    main()
