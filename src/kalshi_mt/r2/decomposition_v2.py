"""Composition decomposition, measured (docs/analysis_plan.md Addendum 7).

Replaces r2/decomposition.py for reporting. That module dropped the interaction
term and DEFINED the aggregate as the sum of the two terms it kept, so the
change it claimed to decompose was never measured. Here the total comes first:

    A = psi_post - psi_pre        pooled Mincer-Zarnowitz slopes, all rows

and each component is the difference between two slopes that are themselves
fitted, one of them on rows reweighted to the other period's category shares:

    C1 = psi_post - psi_post(PRE mix)     W1 = psi_post(PRE mix) - psi_pre
    C2 = psi_pre(POST mix) - psi_pre      W2 = psi_post - psi_pre(POST mix)

There is no leftover term to lose: the interaction is what makes (C1, W1) differ
from (C2, W2), so reporting both orderings shows it instead of hiding it.

Everything runs on sufficient statistics per (event, category, period) cell. A
Mincer-Zarnowitz slope is a function of five sums, so the event bootstrap only
reweights cells and refits exactly, rather than approximating.

W is NOT pure behaviour. Only category shares are held fixed, so W also absorbs
changes inside a category -- its price distribution, horizon mix and series --
and psi is a pooled slope without category intercepts, so C includes differences
in category price levels as well as in category slopes.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import polars as pl
import statsmodels.api as sm

UNMAPPED = "(unmapped)"
N_DRAWS = 999
SEED = 20261226

PRE, POST = 0, 1

# Order is the reporting order. Every entry is a scalar per draw.
QUANTITIES = (
    "psi_pre", "psi_post", "A",
    "psi_pre_common", "psi_post_common", "A_common", "E_post", "E_pre",
    "psi_post_premix", "psi_pre_postmix",
    "C1", "W1", "C2", "W2", "C_mid", "W_mid",
)


@dataclass
class Cells:
    """Sufficient statistics: one row per (event, category, period)."""

    event: np.ndarray     # int code into the pooled event list
    category: np.ndarray  # int code into `categories`
    period: np.ndarray    # PRE | POST
    sums: np.ndarray      # (n_cells, 5): n, Sp, Sy, Spp, Spy -- cents
    categories: list[str]
    n_events: int


def _prepared(panel: pl.DataFrame) -> pl.DataFrame:
    return panel.select(
        # Same clustering unit as r1/regression.py: the event, or the market
        # itself where no event was resolved.
        pl.when(pl.col("event_ticker").is_null() | (pl.col("event_ticker") == ""))
        .then(pl.col("ticker")).otherwise(pl.col("event_ticker")).alias("event"),
        pl.col("category").fill_null(UNMAPPED).alias("category"),
        (pl.col("p") * 100.0).alias("p"),
        ((pl.col("y") - pl.col("p")) * 100.0).alias("d"),
    )


def build_cells(pre: pl.DataFrame, post: pl.DataFrame) -> Cells:
    both = pl.concat([
        _prepared(pre).with_columns(pl.lit(PRE).alias("period")),
        _prepared(post).with_columns(pl.lit(POST).alias("period")),
    ])
    grouped = (
        both.group_by("event", "category", "period")
        .agg(
            pl.len().cast(pl.Float64).alias("n"), pl.col("p").sum().alias("sp"),
            pl.col("d").sum().alias("sy"), (pl.col("p") ** 2).sum().alias("spp"),
            (pl.col("p") * pl.col("d")).sum().alias("spy"),
        )
        # group_by order is not deterministic, and event codes are what the
        # seeded bootstrap draws over: sort, or the seed fixes nothing.
        .sort("event", "category", "period")
    )
    events, event_codes = np.unique(grouped["event"].to_numpy(), return_inverse=True)
    cats, cat_codes = np.unique(grouped["category"].to_numpy(), return_inverse=True)
    return Cells(
        event=event_codes, category=cat_codes, period=grouped["period"].to_numpy(),
        sums=grouped.select("n", "sp", "sy", "spp", "spy").to_numpy(),
        categories=[str(c) for c in cats], n_events=len(events),
    )


def _totals(cells: Cells, event_weights: np.ndarray | None = None) -> np.ndarray:
    """(period, category, 5) sums, optionally with bootstrap event multiplicities."""
    n_cat = len(cells.categories)
    idx = cells.period * n_cat + cells.category
    w = None if event_weights is None else event_weights[cells.event]
    out = np.empty((2 * n_cat, 5))
    for j in range(5):
        col = cells.sums[:, j] if w is None else cells.sums[:, j] * w
        out[:, j] = np.bincount(idx, weights=col, minlength=2 * n_cat)
    return out.reshape(2, n_cat, 5)


def _slope(s: np.ndarray) -> float:
    n, sp, sy, spp, spy = s
    den = n * spp - sp * sp
    return float((n * spy - sp * sy) / den) if den > 0 else float("nan")


def _slope_or_none(s: np.ndarray) -> float | None:
    """For tables: absent or constant-price categories have no slope, and NaN is
    not valid JSON."""
    value = _slope(s) if s[0] > 2 else float("nan")
    return value if np.isfinite(value) else None


def components(totals: np.ndarray) -> dict[str, float]:
    """Every quantity in Addendum 7 B, from (period, category, 5) totals."""
    pre, post = totals[PRE], totals[POST]
    common = (pre[:, 0] > 0) & (post[:, 0] > 0)
    q = {"psi_pre": _slope(pre.sum(axis=0)), "psi_post": _slope(post.sum(axis=0))}
    pre_c, post_c = pre[common], post[common]
    q["psi_pre_common"] = _slope(pre_c.sum(axis=0))
    q["psi_post_common"] = _slope(post_c.sum(axis=0))
    # ROW shares, because the regression weights rows.
    share_pre = pre_c[:, 0] / pre_c[:, 0].sum()
    share_post = post_c[:, 0] / post_c[:, 0].sum()
    q["psi_post_premix"] = _slope((post_c * (share_pre / share_post)[:, None]).sum(axis=0))
    q["psi_pre_postmix"] = _slope((pre_c * (share_post / share_pre)[:, None]).sum(axis=0))

    q["A"] = q["psi_post"] - q["psi_pre"]
    q["A_common"] = q["psi_post_common"] - q["psi_pre_common"]
    q["E_post"] = q["psi_post"] - q["psi_post_common"]
    q["E_pre"] = q["psi_pre"] - q["psi_pre_common"]
    q["C1"] = q["psi_post_common"] - q["psi_post_premix"]
    q["W1"] = q["psi_post_premix"] - q["psi_pre_common"]
    q["C2"] = q["psi_pre_postmix"] - q["psi_pre_common"]
    q["W2"] = q["psi_post_common"] - q["psi_pre_postmix"]
    q["C_mid"] = (q["C1"] + q["C2"]) / 2.0
    q["W_mid"] = (q["W1"] + q["W2"]) / 2.0
    return {k: q[k] for k in QUANTITIES}


def bootstrap(cells: Cells, n_draws: int = N_DRAWS, seed: int = SEED) -> np.ndarray:
    """(n_draws, len(QUANTITIES)). Events are drawn with replacement from the
    pooled PRE+POST list, so one straddling the boundary is drawn whole. Shares
    and the common-category set are recomputed inside every draw."""
    rng = np.random.default_rng(seed)
    out = np.empty((n_draws, len(QUANTITIES)))
    for b in range(n_draws):
        mult = np.bincount(
            rng.integers(0, cells.n_events, cells.n_events), minlength=cells.n_events
        ).astype(float)
        q = components(_totals(cells, mult))
        out[b] = [q[k] for k in QUANTITIES]
    return out


def analytic_total(pre: pl.DataFrame, post: pl.DataFrame) -> dict[str, float]:
    """A and its event-clustered interval from one stacked, row-level OLS. It
    shares no code with `components`, so agreement is a check on both."""
    a, b = _prepared(pre), _prepared(post)
    p = np.concatenate([a["p"].to_numpy(), b["p"].to_numpy()])
    d = np.concatenate([a["d"].to_numpy(), b["d"].to_numpy()])
    t = np.concatenate([np.zeros(len(a)), np.ones(len(b))])
    groups = np.unique(
        np.concatenate([a["event"].to_numpy(), b["event"].to_numpy()]), return_inverse=True
    )[1]
    fit = sm.OLS(d, np.column_stack([np.ones_like(p), p, t, t * p])).fit(
        cov_type="cluster", cov_kwds={"groups": groups}
    )
    est, se = float(fit.params[3]), float(fit.bse[3])
    return {"A": est, "se": se, "ci_lo": est - 1.96 * se, "ci_hi": est + 1.96 * se}


def percentage_allowed(point: dict[str, float], a_ci: tuple[float, float]) -> dict[str, object]:
    """Addendum 7 D, fixed before any of this was computed."""
    a_excludes_zero = a_ci[0] > 0 or a_ci[1] < 0
    same_sign = point["C1"] * point["C2"] > 0
    allowed = bool(a_excludes_zero and same_sign)
    return {
        "a_interval_excludes_zero": bool(a_excludes_zero),
        "c1_c2_same_sign": bool(same_sign),
        "percentage_allowed": allowed,
        "composition_share_of_A_common": point["C_mid"] / point["A_common"] if allowed else None,
        "post_only_share_of_A": point["E_post"] / point["A"] if allowed else None,
    }


def category_table(cells: Cells) -> list[dict[str, object]]:
    totals = _totals(cells)
    n_pre, n_post = totals[PRE][:, 0].sum(), totals[POST][:, 0].sum()
    rows = []
    for i, name in enumerate(cells.categories):
        pre, post = totals[PRE][i], totals[POST][i]
        rows.append({
            "category": name,
            "rows_pre": int(pre[0]), "rows_post": int(post[0]),
            "share_pre": float(pre[0] / n_pre), "share_post": float(post[0] / n_post),
            "clusters_pre": int(((cells.category == i) & (cells.period == PRE)).sum()),
            "clusters_post": int(((cells.category == i) & (cells.period == POST)).sum()),
            "psi_pre": _slope_or_none(pre), "psi_post": _slope_or_none(post),
        })
    return sorted(rows, key=lambda r: -r["share_post"])


def decompose_measured(
    pre: pl.DataFrame, post: pl.DataFrame, n_draws: int = N_DRAWS, seed: int = SEED,
) -> dict[str, object]:
    """One full run of Addendum 7 A-D on a PRE and a POST sample."""
    cells = build_cells(pre, post)
    totals = _totals(cells)
    point = components(totals)
    draws = bootstrap(cells, n_draws=n_draws, seed=seed)
    if not np.isfinite(draws).all():
        raise ValueError("a bootstrap draw produced an undefined slope")
    lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
    ci = {k: (float(lo[i]), float(hi[i])) for i, k in enumerate(QUANTITIES)}
    analytic = analytic_total(pre, post)
    if abs(analytic["A"] - point["A"]) > 1e-8:
        raise ValueError(f"A disagrees with row-level OLS: {point['A']} vs {analytic['A']}")
    has_pre, has_post = totals[PRE][:, 0] > 0, totals[POST][:, 0] > 0
    names = np.array(cells.categories)
    return {
        "n_pre": len(pre), "n_post": len(post),
        "events_pre": len(np.unique(cells.event[cells.period == PRE])),
        "events_post": len(np.unique(cells.event[cells.period == POST])),
        "common_categories": names[has_pre & has_post].tolist(),
        "post_only_categories": names[~has_pre & has_post].tolist(),
        "pre_only_categories": names[has_pre & ~has_post].tolist(),
        "estimates": {k: {"point": point[k], "ci_lo": ci[k][0], "ci_hi": ci[k][1]} for k in QUANTITIES},
        "analytic_A": analytic,
        "rule_d": percentage_allowed(point, ci["A"]),
        "categories": category_table(cells),
    }
