"""Addendum 7 F. The total is always computed here WITHOUT the module under test
(row-level OLS), because the defect being replaced was an identity that held by
construction: a total defined as the sum of its parts cannot catch a missing part.
"""

from __future__ import annotations

import numpy as np
import polars as pl
import pytest
import statsmodels.api as sm

from kalshi_mt.r1.panel import PANEL_SCHEMA
from kalshi_mt.r2.decomposition import decompose
from kalshi_mt.r2.decomposition_v2 import (
    UNMAPPED,
    bootstrap,
    build_cells,
    components,
    decompose_measured,
    percentage_allowed,
)
from kalshi_mt.r2.decomposition_v2 import _totals as totals_of
from kalshi_mt.r2.regression import BoundaryCoefficients, CategoryR2Result


def _rows(category, n, slope, prefix, rng, event_size=4):
    """Rows whose (Y-P) on P slope is `slope`: y is set to its expectation, not
    drawn, so the fixture's slopes are exact and the test needs no tolerance for
    sampling noise."""
    p = rng.uniform(0.05, 0.95, n)
    y = p + slope * (p - 0.5)
    return [
        {"ticker": f"{prefix}{category}{i}", "event_ticker": f"{prefix}{category}E{i // event_size}",
         "series_ticker": category, "lookback_day": 0, "category": category,
         "close_time_epoch": 0, "side": "yes", "y": float(y[i]), "p": float(p[i]),
         "source": "tape", "count_fp": 1.0, "taker_outcome_side": "yes"}
        for i in range(n)
    ]


# Both the weights (80/20 -> 20/80) and the slopes change.
SLOPES = {"A": (0.02, 0.10), "B": (0.08, -0.06)}
SIZES = {"A": (800, 200), "B": (200, 800)}


@pytest.fixture
def two_categories():
    rng = np.random.default_rng(1)
    pre, post = [], []
    for c in ("A", "B"):
        pre += _rows(c, SIZES[c][0], SLOPES[c][0], "pre", rng)
        post += _rows(c, SIZES[c][1], SLOPES[c][1], "post", rng)
    return pl.DataFrame(pre, schema=PANEL_SCHEMA), pl.DataFrame(post, schema=PANEL_SCHEMA)


def _ols_slope(df, weights=None):
    p = df["p"].to_numpy() * 100
    d = (df["y"].to_numpy() - df["p"].to_numpy()) * 100
    w = np.ones(len(df)) if weights is None else weights
    return float(sm.WLS(d, sm.add_constant(p), weights=w).fit().params[1])


def _measured(pre, post):
    return components(totals_of(build_cells(pre, post)))


def test_total_and_every_reweighted_slope_match_row_level_regressions(two_categories):
    pre, post = two_categories
    q = _measured(pre, post)
    assert q["A"] == pytest.approx(_ols_slope(post) - _ols_slope(pre), abs=1e-10)
    to_pre = np.where(post["category"].to_numpy() == "A", 0.8 / 0.2, 0.2 / 0.8)
    to_post = np.where(pre["category"].to_numpy() == "A", 0.2 / 0.8, 0.8 / 0.2)
    assert q["psi_post_premix"] == pytest.approx(_ols_slope(post, to_pre), abs=1e-10)
    assert q["psi_pre_postmix"] == pytest.approx(_ols_slope(pre, to_post), abs=1e-10)


def test_each_pair_sums_to_the_independently_measured_total(two_categories):
    pre, post = two_categories
    q = _measured(pre, post)
    total = _ols_slope(post) - _ols_slope(pre)
    for c, w in (("C1", "W1"), ("C2", "W2"), ("C_mid", "W_mid")):
        assert abs(q[c] + q[w] - total) < 1e-10


def test_the_old_formula_fails_the_same_panel(two_categories):
    """Same data, the superseded formula: its total misses both the measured
    change in the pooled slope and the change in the weighted average slope."""
    pre, post = two_categories

    def fit(c):
        base = _ols_slope(pre.filter(pl.col("category") == c))
        delta = _ols_slope(post.filter(pl.col("category") == c)) - base
        coef = BoundaryCoefficients(delta=delta, alpha=0.0, delta_se=1.0, delta_ci_lo=0.0,
                                    delta_ci_hi=0.0, used_wild_bootstrap=False)
        return CategoryR2Result(category=c, n=1, n_clusters=1, alpha_c=0.0, psi_c=base,
                                fee=coef, publication=coef)

    w0, w1 = {"A": 0.8, "B": 0.2}, {"A": 0.2, "B": 0.8}
    old = decompose({c: fit(c) for c in "AB"}, w0, w1)
    weighted_change = sum(w1[c] * SLOPES[c][1] - w0[c] * SLOPES[c][0] for c in "AB")
    measured = _ols_slope(post) - _ols_slope(pre)
    assert old.aggregate == pytest.approx(0.072, abs=1e-9)
    assert weighted_change == pytest.approx(-0.060, abs=1e-9)
    assert abs(old.aggregate - measured) > 0.1
    assert old.aggregate * measured < 0  # wrong sign, as in the published result


def test_post_only_and_unmapped_categories_get_their_own_line(two_categories):
    pre, post = two_categories
    rng = np.random.default_rng(2)
    extra = pl.DataFrame(_rows("New", 300, 0.5, "post", rng), schema=PANEL_SCHEMA)
    null = pl.DataFrame(_rows("N", 100, -0.4, "post", rng), schema=PANEL_SCHEMA).with_columns(
        pl.lit(None, dtype=pl.String).alias("category"))
    bigger = pl.concat([post, extra, null])
    r = decompose_measured(pre, bigger, n_draws=5)
    assert r["post_only_categories"] == [UNMAPPED, "New"]
    e = {k: v["point"] for k, v in r["estimates"].items()}
    assert abs(e["A_common"] + e["E_post"] - e["E_pre"] - e["A"]) < 1e-10
    assert e["E_pre"] == 0.0
    assert e["A"] == pytest.approx(_ols_slope(bigger) - _ols_slope(pre), abs=1e-10)
    # Common-category components are untouched by what exists only in POST.
    assert e["C1"] == pytest.approx(_measured(pre, post)["C1"], abs=1e-12)


def test_only_weights_changing_is_all_composition_and_only_slopes_none():
    rng = np.random.default_rng(3)
    a, b = _rows("A", 400, 0.10, "x", rng), _rows("B", 400, 0.02, "x", rng)
    base = pl.DataFrame(a + b, schema=PANEL_SCHEMA)
    shifted = pl.DataFrame(a + b + b + b, schema=PANEL_SCHEMA)  # same rows, B tripled
    q = _measured(base, shifted)
    assert abs(q["W1"]) < 1e-10 and abs(q["W2"]) < 1e-10 and q["C_mid"] < -0.005
    steeper = base.with_columns((pl.col("y") + 0.05 * (pl.col("p") - 0.5)).alias("y"))
    q = _measured(base, steeper)
    assert abs(q["C1"]) < 1e-10 and abs(q["C2"]) < 1e-10
    assert q["W_mid"] == pytest.approx(0.05, abs=1e-10)


def test_bootstrap_is_seeded_keeps_the_identity_and_ignores_row_order(two_categories):
    pre, post = two_categories
    first = bootstrap(build_cells(pre, post), n_draws=20)
    again = bootstrap(build_cells(pre.sample(fraction=1.0, shuffle=True, seed=9), post), n_draws=20)
    np.testing.assert_allclose(first, again, atol=1e-10)
    from kalshi_mt.r2.decomposition_v2 import QUANTITIES
    col = {k: first[:, i] for i, k in enumerate(QUANTITIES)}
    np.testing.assert_allclose(col["C1"] + col["W1"], col["A_common"], atol=1e-10)
    np.testing.assert_allclose(col["C2"] + col["W2"], col["A_common"], atol=1e-10)
    assert first[:, 2].std() > 0


@pytest.mark.parametrize(("c1", "c2", "ci", "allowed"), [
    (0.02, 0.01, (0.01, 0.05), True),
    (0.02, -0.01, (0.01, 0.05), False),   # orderings disagree
    (0.02, 0.01, (-0.01, 0.05), False),   # total not distinguishable from zero
    (-0.02, -0.01, (-0.05, -0.01), True),
])
def test_rule_d(c1, c2, ci, allowed):
    point = {"C1": c1, "C2": c2, "C_mid": (c1 + c2) / 2, "A_common": 0.03, "A": 0.03, "E_post": 0.0}
    r = percentage_allowed(point, ci)
    assert r["percentage_allowed"] is allowed
    assert (r["composition_share_of_A_common"] is None) is (not allowed)
