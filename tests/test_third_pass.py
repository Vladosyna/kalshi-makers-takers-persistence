"""Addendum 9: slopes on shared draws, and the quote sample's allocation."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import polars as pl
import pytest

from kalshi_mt.r2 import decomposition_v2 as dv2
from kalshi_mt.r2.paired import paired_slopes

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))


def _sample(seed: int, n_events: int = 60, bounce: float = 0.0, first: int = 0) -> pl.DataFrame:
    """Calibrated prices, then `bounce` added to or taken from each at random."""
    rng = np.random.default_rng(seed)
    rows = []
    for e in range(first, first + n_events):
        for j in range(5):
            p = rng.uniform(0.1, 0.9)
            y = float(rng.uniform() < p)
            rows.append({"ticker": f"E{e}-{j}", "event_ticker": f"E{e}", "category": "Sports" if e % 3 else "Politics",
                         "y": y, "p": p + bounce * rng.choice([-1.0, 1.0])})
    return pl.DataFrame(rows)


def test_shared_draws_are_the_decomposition_bootstrap():
    pre, post = _sample(1), _sample(2, first=50)
    s = paired_slopes({"pre": pre, "post": post, "sports": post.filter(pl.col("category") == "Sports")}, n_draws=50)
    cells = dv2.build_cells(pre, post)
    want, point = dv2.bootstrap(cells, n_draws=50), dv2.components(dv2._totals(cells))
    names = list(dv2.QUANTITIES)
    for name, quantity in (("pre", "psi_pre"), ("post", "psi_post")):
        assert s.point[name] == pytest.approx(point[quantity], abs=1e-12)
        np.testing.assert_allclose(s.draws[name], want[:, names.index(quantity)], atol=1e-12)
    a = want[:, names.index("A")]
    d = s.difference("post", "pre")
    assert (d["ci_lo"], d["ci_hi"]) == pytest.approx(tuple(np.percentile(a, [2.5, 97.5])), abs=1e-12)
    assert s.level("pre")["events"] == 60 and s.level("pre")["n"] == 300


def test_bounce_alone_makes_the_slope_negative_and_the_paired_difference_sees_it():
    """The mechanism part B looks for, on data that has nothing else in it."""
    fair, bounced = _sample(3, n_events=3000), _sample(3, n_events=3000, bounce=0.07)
    s = paired_slopes({"last": bounced, "two_sided": fair}, n_draws=100)
    expected = -(0.07 ** 2) / (fair["p"].var() + 0.07 ** 2)
    assert s.point["last"] - s.point["two_sided"] == pytest.approx(expected, abs=0.02)
    assert s.difference("two_sided", "last")["ci_lo"] > 0


def test_an_undefined_slope_is_an_error_not_a_nan():
    lonely = _sample(4).filter(pl.col("event_ticker") == "E1")
    with pytest.raises(ValueError, match="undefined"):
        paired_slopes({"all": _sample(4), "one": lonely}, n_draws=50).level("one")


def test_allocation_is_proportional_and_adds_up():
    from fetch_open_quotes import allocate

    sizes = {"Sports": 583, "Politics": 12, "Climate": 155, "World": 1, "Exotics": 249}
    got = allocate(sizes, 100)
    assert sum(got.values()) == 100
    assert all(abs(got[k] - 100 * v / 1000) < 1 for k, v in sizes.items())


def test_averaging_two_calibrated_prices_gives_a_positive_slope():
    """The flaw of the two-sided price (Addendum 9, note), and the size the report
    gives it: a quarter of the mean squared gap over the variance of the average."""
    rng = np.random.default_rng(5)
    old = rng.uniform(0.2, 0.8, 400_000)
    new = old + rng.choice([-0.15, 0.15], old.size)  # a fair update: its mean is the old price
    y = (rng.uniform(size=old.size) < new).astype(float)
    def psi(p):
        return np.cov(p, y)[0, 1] / np.var(p, ddof=1) - 1
    average = (old + new) / 2
    assert psi(old) == pytest.approx(0, abs=0.01) and psi(new) == pytest.approx(0, abs=0.01)
    assert psi(average) == pytest.approx(((new - old) ** 2).mean() / 4 / average.var(), abs=0.01)
    assert psi(average) > 0.1
