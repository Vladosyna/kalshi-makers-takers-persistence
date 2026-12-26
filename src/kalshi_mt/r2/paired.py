"""Slopes on several overlapping samples, on the same event draws (Addendum 9).

decomposition_v2 bootstraps one PRE and one POST sample. Here any number of samples
share the draws, so the difference between two slopes -- two prices on the same
contracts, or one category in two periods -- gets an interval that respects how
strongly the two move together.

The draws are decomposition_v2's own: same event list, same seed, same generator
calls. A slope that both modules compute therefore has the same interval in both.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import polars as pl

from kalshi_mt.r2.decomposition_v2 import N_DRAWS, SEED, _prepared, _slope


@dataclass
class Slopes:
    point: dict[str, float]
    draws: dict[str, np.ndarray]
    n: dict[str, int]
    events: dict[str, int]

    @staticmethod
    def _interval(point: float, draws: np.ndarray) -> dict[str, float]:
        if not np.isfinite(draws).all():
            raise ValueError("a bootstrap draw produced an undefined slope")
        lo, hi = np.percentile(draws, [2.5, 97.5])
        return {"point": point, "ci_lo": float(lo), "ci_hi": float(hi)}

    def level(self, name: str) -> dict[str, float]:
        return {**self._interval(self.point[name], self.draws[name]), "n": self.n[name], "events": self.events[name]}

    def difference(self, a: str, b: str) -> dict[str, float]:
        """psi(a) - psi(b), draw by draw."""
        return self._interval(self.point[a] - self.point[b], self.draws[a] - self.draws[b])


def paired_slopes(samples: dict[str, pl.DataFrame], n_draws: int = N_DRAWS, seed: int = SEED) -> Slopes:
    """One slope per sample. Events are drawn from the union of all samples' events,
    so include the whole PRE and POST samples, not only the subsets of interest."""
    sums = {
        name: _prepared(df).group_by("event").agg(
            pl.len().cast(pl.Float64).alias("n"), pl.col("p").sum().alias("sp"), pl.col("d").sum().alias("sy"),
            (pl.col("p") ** 2).sum().alias("spp"), (pl.col("p") * pl.col("d")).sum().alias("spy"))
        for name, df in samples.items()
    }
    events = np.unique(np.concatenate([s["event"].to_numpy() for s in sums.values()]))
    stats = np.zeros((len(events), 5 * len(sums)))
    for i, s in enumerate(sums.values()):
        stats[np.searchsorted(events, s["event"].to_numpy()), 5 * i: 5 * i + 5] = (
            s.select("n", "sp", "sy", "spp", "spy").to_numpy())
    def slopes(totals: np.ndarray) -> list[float]:
        return [_slope(t) for t in totals.reshape(-1, 5)]
    rng, draws = np.random.default_rng(seed), np.empty((n_draws, len(sums)))
    for b in range(n_draws):
        mult = np.bincount(rng.integers(0, len(events), len(events)), minlength=len(events)).astype(float)
        draws[b] = slopes(mult @ stats)
    point = slopes(stats.sum(axis=0))
    return Slopes(point=dict(zip(sums, point, strict=True)),
                  draws={name: draws[:, i] for i, name in enumerate(sums)},
                  n={name: len(df) for name, df in samples.items()},
                  events={name: len(s) for name, s in sums.items()})
