"""Series-level difference-in-differences for the maker-fee question
(docs/analysis_plan.md Addendum 3).

Why this exists
---------------
§2.1 specifies `delta_fee` as the slope break at a single exchange-wide date.
Sourcing Kalshi's published fee schedules (docs/sources/fees/, 16 dated
captures) showed there was no exchange-wide fee change: the maker fee is a
surcharge on an enumerated list of SERIES -- 29 at introduction on 2025-05-13,
then 39, 48, 101, 111 as series were added and a few removed. In the window
the first list was in force, the treated series were 5.3% of in-scope markets
and 25.9% of traded volume.

So `delta_fee` as originally written estimates a break whose treatment reached
a twentieth of the sample, and a null on it says little about fees. The same
fact supplies a better design: treated and untreated series trade side by side
in the same months, giving a within-venue control group.

The estimand
------------
Treatment is TIME-VARYING and STAGGERED -- a market is treated if its series
was on the maker-fee list on the day it closed, which this module reads
straight off `data/fees.yaml` rather than re-encoding the dates:

    (Y-P) = alpha + psi*P
          + alpha_E*Ever + delta_E*(Ever*P)          # treated-series baseline
          + alpha_M*Month + delta_M*(Month*P)        # common calendar path
          + alpha_D*Now + delta_D*(Now*P)            # <- the estimand
          + epsilon

`Ever` absorbs any permanent difference between treated and untreated series
(sports and macro series are not like politics markets, in level OR in slope).
The month terms absorb whatever happened exchange-wide that month, including
the publication boundary and the sports-composition shift. `delta_D` is then
identified off variation WITHIN a month BETWEEN series that had the fee that
month and series that did not: the differential change in the favorite-longshot
slope caused by charging makers.

Standard errors cluster on the event, as everywhere else in this repo
(spec S4's nesting argument), with the same wild cluster bootstrap fallback
below 50 clusters that r2/regression.py uses.

Known limitation, stated rather than discovered
-----------------------------------------------
Staggered adoption plus two-way fixed effects is the Goodman-Bacon /
Callaway-Sant'Anna problem: already-treated units serve as controls for
later-treated ones, and with heterogeneous dynamic effects the estimator can
put negative weight on some comparisons.

`clean_controls=True` is NOT a difference-in-differences (Addendum 10)
---------------------------------------------------------------------
Addendum 3 specified `fit_did(..., clean_controls=True)` as the robust variant:
each treated observation compared only against NEVER-treated series, and the
one to report if the two disagreed. That was wrong, and the first version of
the paper reported it. Keeping only charged rows and never-charged series drops
every row a charged series has while it is not charged. Those rows are the
baseline. Without them `Ever` and `Now` are one column, and what is left is the
WITHIN-MONTH CONTRAST: the slope of charged series minus the slope of
never-charged series in the same months. Any permanent difference between the
two groups is counted as an effect of the fee.

The two fits therefore answer different questions, and their agreement is not
evidence of anything. The difference-in-differences is `clean_controls=False`.
The argument, the `clean_controls` key and the "twfe" key keep their names
because the locked artifacts were written with them.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import numpy as np
import polars as pl
import statsmodels.api as sm

from kalshi_mt.fees.schedule import FeeScheduleGapError, entry_for
from kalshi_mt.r2.regression import (
    WILD_BOOTSTRAP_CLUSTER_THRESHOLD,
    _cluster_ids,
    _wild_cluster_bootstrap_ci,
)


@dataclass
class DidResult:
    """delta_did is the estimand: the differential change in the MZ slope for
    series while they carry a maker fee, net of the common calendar path and
    of any permanent treated/untreated difference. Units are the same as psi
    (cents of (Y-P) per cent of P).

    With clean_controls=True the permanent difference is NOT netted out:
    delta_did is then the within-month contrast (module docstring)."""

    delta_did: float
    delta_did_se: float
    delta_did_ci_lo: float
    delta_did_ci_hi: float
    alpha_did: float
    psi_untreated: float
    delta_ever: float           # permanent slope difference of treated series
    n: int
    n_clusters: int
    n_treated_obs: int
    n_control_obs: int
    n_treated_series: int
    months: int
    used_wild_bootstrap: bool
    clean_controls: bool
    # Event-clustered, also where delta_did itself uses the wild bootstrap.
    delta_ever_se: float = float("nan")


def treated_flags(
    panel: pl.DataFrame, fee_schedule: dict[str, Any],
) -> tuple[np.ndarray, np.ndarray]:
    """(now, ever) treatment indicators for each panel row.

    `now` asks the fee schedule the same question the fee code asks: does a
    maker fill in this series, on this market's closing date, actually cost
    anything? Reading it off `entry_for` rather than re-listing the dates here
    means the DiD and the net-return layers can never disagree about who was
    treated -- one artifact, one answer.

    `ever` is series-level: 1 for every row of a series that is treated at any
    point in the panel's own span. It is deliberately NOT "treated at any point
    in history" -- a series first treated after the panel ends contributes no
    variation and would only dilute the control group.
    """
    if panel.is_empty():
        return np.zeros(0), np.zeros(0)

    series = panel["series_ticker"].to_list()
    close_epoch = panel["close_time_epoch"].to_list()

    # One lookup per (series, date) pair, not per row: a panel carries up to 11
    # rows per market and every one of them shares a closing date.
    cache: dict[tuple[str | None, str], bool] = {}

    def charged(series_ticker: str | None, epoch: int | None) -> bool:
        if series_ticker is None or epoch is None:
            return False
        as_of = datetime.fromtimestamp(epoch, tz=UTC).strftime("%Y-%m-%d")
        key = (series_ticker, as_of)
        if key not in cache:
            try:
                entry = entry_for(fee_schedule, "maker", as_of, series_ticker=series_ticker)
                cache[key] = entry.get("form") != "none" and float(entry.get("rate", 0.0)) != 0.0
            except FeeScheduleGapError:
                cache[key] = False
        return cache[key]

    now = np.array([charged(s, e) for s, e in zip(series, close_epoch, strict=True)], dtype=float)
    treated_series = {s for s, flag in zip(series, now, strict=True) if flag and s is not None}
    ever = np.array([1.0 if s in treated_series else 0.0 for s in series], dtype=float)
    return now, ever


def _month_index(close_epoch: np.ndarray) -> np.ndarray:
    """Calendar-month label per row, as YYYYMM integers."""
    return np.array([
        int(datetime.fromtimestamp(int(e), tz=UTC).strftime("%Y%m")) for e in close_epoch
    ])


def fit_did(
    panel: pl.DataFrame,
    fee_schedule: dict[str, Any],
    *,
    clean_controls: bool = False,
    n_wild_bootstrap: int = 999,
    seed: int = 0,
) -> DidResult | None:
    """Fit the maker-fee DiD on a Yes-only panel (r1/panel.py's PANEL_SCHEMA).

    clean_controls=True fits the within-month contrast instead, which has no
    baseline and is not an estimate of the fee's effect (module docstring).

    Returns None when the design is not identified: no treated rows, no
    control rows, fewer than two months, fewer than two event clusters, or no
    price variation. A None here means "this cannot be estimated on this
    sample", which callers must report as such -- never as a null result.
    """
    if panel.is_empty() or "series_ticker" not in panel.columns:
        return None

    now, ever = treated_flags(panel, fee_schedule)
    if now.sum() == 0:
        return None

    if clean_controls:
        # Drop control observations drawn from ever-treated series, so every
        # comparison is treated-vs-never-treated. This also drops the treated
        # series' own baseline -- see the module docstring.
        keep = (now == 1.0) | (ever == 0.0)
        panel = panel.filter(pl.Series(keep))
        now, ever = now[keep], ever[keep]
        if panel.is_empty() or now.sum() == 0:
            return None

    y = panel["y"].to_numpy()
    p = panel["p"].to_numpy()
    close_epoch = panel["close_time_epoch"].to_numpy()
    y_minus_p_cents = (y - p) * 100.0
    p_cents = p * 100.0
    if np.ptp(p_cents) == 0:
        return None

    months = _month_index(close_epoch)
    unique_months = np.unique(months)
    if len(unique_months) < 2:
        return None
    n_control = int((now == 0.0).sum())
    if n_control == 0:
        return None

    # Month dummies AND month-x-price interactions: the estimand is a slope,
    # so a common calendar path has to be allowed in the slope too, not just
    # in the level. First month dropped as the reference.
    month_cols = []
    for m in unique_months[1:]:
        d = (months == m).astype(float)
        month_cols.append(d)
        month_cols.append(d * p_cents)

    # The `ever` terms exist to absorb permanent treated-vs-untreated
    # differences while a treated series is still untreated. Under
    # clean_controls those rows are exactly what was dropped, so `ever` and
    # `now` become the same column and the design goes rank-deficient. They
    # are omitted there, which is what turns the fit into a contrast: the
    # permanent difference they would have absorbed stays in delta_did.
    base_cols = [np.ones_like(p_cents), p_cents]
    if not clean_controls:
        base_cols += [ever, ever * p_cents]
    delta_idx = len(base_cols) + 1  # now*p_cents sits right after `now`
    x = np.column_stack([*base_cols, now, now * p_cents, *month_cols])
    del month_cols  # a second copy of nearly all of x: over a gigabyte on the full panel

    clusters = _cluster_ids(panel)
    n_clusters = len(np.unique(clusters))
    if n_clusters < 2 or len(panel) <= x.shape[1]:
        return None
    if np.linalg.matrix_rank(x) < x.shape[1]:
        # Collinear design -- e.g. treatment perfectly aligned with one month,
        # which happens on a short panel. Not estimable; say so.
        return None

    fit = sm.OLS(y_minus_p_cents, x).fit(cov_type="cluster", cov_kwds={"groups": clusters})
    use_wild = n_clusters < WILD_BOOTSTRAP_CLUSTER_THRESHOLD
    delta = float(fit.params[delta_idx])
    if use_wild:
        delta_se, ci_lo, ci_hi = _wild_cluster_bootstrap_ci(
            y_minus_p_cents, x, clusters, delta_idx, n_reps=n_wild_bootstrap, seed=seed,
        )
    else:
        delta_se = float(fit.bse[delta_idx])
        ci_lo, ci_hi = delta - 1.96 * delta_se, delta + 1.96 * delta_se

    treated_series = {
        s for s, flag in zip(panel["series_ticker"].to_list(), now, strict=True) if flag and s is not None
    }
    return DidResult(
        delta_did=delta,
        delta_did_se=delta_se,
        delta_did_ci_lo=ci_lo,
        delta_did_ci_hi=ci_hi,
        alpha_did=float(fit.params[delta_idx - 1]),
        psi_untreated=float(fit.params[1]),
        # No `ever` term under clean_controls (see the design-matrix note);
        # nan rather than 0.0 so a reader cannot mistake "not estimated" for
        # "estimated at zero".
        delta_ever=float("nan") if clean_controls else float(fit.params[3]),
        n=len(panel),
        n_clusters=n_clusters,
        n_treated_obs=int(now.sum()),
        n_control_obs=n_control,
        n_treated_series=len(treated_series),
        months=len(unique_months),
        used_wild_bootstrap=use_wild,
        clean_controls=clean_controls,
        delta_ever_se=float("nan") if clean_controls else float(fit.bse[3]),
    )


def run_did_pair(
    panel: pl.DataFrame, fee_schedule: dict[str, Any], *, n_wild_bootstrap: int = 999, seed: int = 0,
) -> dict[str, DidResult | None]:
    """Both fits of Addendum 3, always reported together: "twfe" is the
    difference-in-differences, "clean_controls" the within-month contrast.
    They estimate different things, so agreement between them says nothing
    about staggered-adoption weighting (Addendum 10, module docstring)."""
    return {
        "twfe": fit_did(panel, fee_schedule, clean_controls=False,
                        n_wild_bootstrap=n_wild_bootstrap, seed=seed),
        "clean_controls": fit_did(panel, fee_schedule, clean_controls=True,
                                  n_wild_bootstrap=n_wild_bootstrap, seed=seed),
    }


# ---------------------------------------------------------------------------
# Event study: the identifying assumption, made testable
# ---------------------------------------------------------------------------

# Event-time window in months around each series' OWN first treatment month.
# Endpoints are binned rather than dropped, so a market seen nine months after
# treatment still contributes instead of silently leaving the sample and
# changing the composition of the very comparison being made.
EVENT_LEADS = 6
EVENT_LAGS = 9
# k = -1 is the omitted reference. Every coefficient is therefore read as a
# difference from the month immediately before treatment.
EVENT_REFERENCE = -1


@dataclass
class EventStudyResult:
    """Per-event-time slope shifts, plus the joint pre-trend test.

    `coefficients` maps event time k (months from a series' own first treatment
    month, endpoints binned) to the interaction delta_k on (D_k * P): the
    differential favorite-longshot slope at that distance from treatment,
    relative to k = -1.

    PRE-PERIOD COEFFICIENTS ARE THE POINT. delta_did assumes treated and
    untreated series would have moved in parallel absent the fee, and that
    assumption is not testable directly -- but its observable implication is:
    if the slopes were already diverging before Kalshi charged anybody, the
    pre-period deltas will say so. `pretrend_p` is a joint Wald test that all
    of them are zero.
    """

    coefficients: dict[int, float]
    std_errors: dict[int, float]
    ci_lo: dict[int, float]
    ci_hi: dict[int, float]
    pretrend_chi2: float
    pretrend_df: int
    pretrend_p: float
    # Post-treatment joint test. Reading significance off individual event-time
    # coefficients invites a multiple-comparisons error: ten post-period tests
    # at 5% produce a "significant" month about forty percent of the time under
    # the null. The joint test is what decides whether there is dynamics at all.
    posttrend_chi2: float
    posttrend_df: int
    posttrend_p: float
    reference: int
    n: int
    n_clusters: int
    n_treated_series: int
    n_cohorts: int
    clean_controls: bool
    # Mean post-treatment coefficient minus mean pre-treatment one, k = -1 counted
    # as the zero it is by construction (Addendum 9, C). The joint tests compare
    # every month with k = -1 alone, so an unusual reference month moves them. Here
    # it is one pre-treatment month among several, and which month is omitted does
    # not change the answer.
    mean_pre: float
    mean_post: float
    mean_contrast: float
    mean_contrast_se: float


def _ordinal_month(close_epoch: np.ndarray) -> np.ndarray:
    """Months since year 0, so event time is plain subtraction. YYYYMM labels
    cannot be subtracted -- 202601 minus 202512 is 89, not 1."""
    return np.array([
        (lambda d: d.year * 12 + (d.month - 1))(
            datetime.fromtimestamp(int(e), tz=UTC)
        )
        for e in close_epoch
    ])


def fit_event_study(
    panel: pl.DataFrame,
    fee_schedule: dict[str, Any],
    *,
    clean_controls: bool = True,
    leads: int = EVENT_LEADS,
    lags: int = EVENT_LAGS,
) -> EventStudyResult | None:
    """Leads-and-lags version of fit_did, for the parallel-trends check.

    `clean_controls` is only a label on the result here. All rows of treated
    series are kept, whatever its value: unlike fit_did(clean_controls=True),
    the event study has a baseline.

    Returns None when the design is not identified -- no treated rows, a single
    cohort with no never-treated controls, or a rank-deficient design. As
    everywhere else here, that is reported as "not identified" and never as a
    null.
    """
    if panel.is_empty() or "series_ticker" not in panel.columns:
        return None

    now, ever = treated_flags(panel, fee_schedule)
    if now.sum() == 0:
        return None

    # NO clean-controls FILTER HERE, and the difference from fit_did is the
    # entire point. fit_did(clean_controls=True) drops not-yet-treated rows of
    # treated series. Those rows ARE the pre-period. Dropping them leaves an event study with no leads at
    # all -- which is exactly what the first run of this function produced, and
    # what the synthetic test caught: post-treatment effects recovered
    # correctly, every pre-period coefficient missing.
    #
    # The comparison group is instead the never-treated series, which anchor
    # the common calendar path while each treated cohort's own dynamics are
    # absorbed by its event-time dummies. `clean_controls` is kept in the
    # signature so callers can label which sample a result belongs to, but it
    # cannot mean here what it means there.
    y = panel["y"].to_numpy()
    p = panel["p"].to_numpy()
    y_minus_p_cents = (y - p) * 100.0
    p_cents = p * 100.0
    if np.ptp(p_cents) == 0:
        return None

    om = _ordinal_month(panel["close_time_epoch"].to_numpy())
    series = np.array([s if s is not None else "" for s in panel["series_ticker"].to_list()])

    # Each series' OWN first treated month -- the cohort date. A series never
    # observed treated has none, and stays a pure control contributing only to
    # the common calendar path.
    first_treated: dict[str, int] = {}
    for s, m, t in zip(series, om, now, strict=True):
        if t and (s not in first_treated or m < first_treated[s]):
            first_treated[s] = m
    if not first_treated:
        return None

    # Event time, with never-treated rows parked outside the window entirely.
    NEVER = np.iinfo(np.int64).min
    k = np.array([
        (m - first_treated[s]) if s in first_treated else NEVER
        for s, m in zip(series, om, strict=True)
    ])
    k_binned = np.where(k == NEVER, NEVER, np.clip(k, -leads, lags))

    months = _month_index(panel["close_time_epoch"].to_numpy())
    unique_months = np.unique(months)
    if len(unique_months) < 2:
        return None

    month_cols = []
    for m in unique_months[1:]:
        d = (months == m).astype(float)
        month_cols += [d, d * p_cents]

    event_ks = [j for j in range(-leads, lags + 1) if j != EVENT_REFERENCE]
    event_cols, kept_ks = [], []
    for j in event_ks:
        d = (k_binned == j).astype(float)
        if d.sum() == 0:
            continue  # no rows at this distance; report it missing, not zero
        event_cols += [d, d * p_cents]
        kept_ks.append(j)
    if not kept_ks:
        return None

    # `ever` stays in regardless: with treated pre-periods retained it is no
    # longer collinear with `now`, and it is what absorbs the PERMANENT level
    # and slope difference between series Kalshi chose to charge and series it
    # did not. That difference is real and expected -- see the selection
    # discussion in the paper -- and leaving it in the residual would load it
    # onto the event-time coefficients.
    base_cols = [np.ones_like(p_cents), p_cents, ever, ever * p_cents]
    x = np.column_stack([*base_cols, *event_cols, *month_cols])

    clusters = _cluster_ids(panel)
    n_clusters = len(np.unique(clusters))
    if n_clusters < 2 or len(panel) <= x.shape[1]:
        return None
    if np.linalg.matrix_rank(x) < x.shape[1]:
        return None

    fit = sm.OLS(y_minus_p_cents, x).fit(cov_type="cluster", cov_kwds={"groups": clusters})

    # Interaction columns sit at base + 2*i + 1 (level first, then slope).
    base = len(base_cols)
    slope_idx = {j: base + 2 * i + 1 for i, j in enumerate(kept_ks)}
    coefs = {j: float(fit.params[idx]) for j, idx in slope_idx.items()}
    ses = {j: float(fit.bse[idx]) for j, idx in slope_idx.items()}
    lo = {j: coefs[j] - 1.96 * ses[j] for j in kept_ks}
    hi = {j: coefs[j] + 1.96 * ses[j] for j in kept_ks}

    # Joint Wald test on every PRE-treatment interaction. Eyeballing a plot is
    # not a test, and a referee will ask for this number specifically.
    def _joint(ks: list[int]) -> tuple[float, int, float]:
        if not ks:
            return float("nan"), 0, float("nan")
        r = np.zeros((len(ks), x.shape[1]))
        for row, j in enumerate(ks):
            r[row, slope_idx[j]] = 1.0
        w = fit.wald_test(r, use_f=False, scalar=True)
        return float(w.statistic), len(ks), float(w.pvalue)

    chi2, df, pval = _joint([j for j in kept_ks if j < EVENT_REFERENCE])
    post_ks = [j for j in kept_ks if j > EVENT_REFERENCE]
    pre_ks = [j for j in kept_ks if j < EVENT_REFERENCE]
    post_chi2, post_df, post_p = _joint(post_ks)

    contrast, mean_pre, mean_post, contrast_se = (float("nan"),) * 4
    if post_ks and pre_ks:
        r = np.zeros(x.shape[1])
        for j in post_ks:
            r[slope_idx[j]] = 1.0 / len(post_ks)
        for j in pre_ks:
            r[slope_idx[j]] = -1.0 / (len(pre_ks) + 1)  # + 1: the reference month, zero
        mean_post = sum(coefs[j] for j in post_ks) / len(post_ks)
        mean_pre = sum(coefs[j] for j in pre_ks) / (len(pre_ks) + 1)
        contrast = float(r @ fit.params)
        contrast_se = float(np.sqrt(r @ fit.cov_params() @ r))

    return EventStudyResult(
        coefficients=coefs, std_errors=ses, ci_lo=lo, ci_hi=hi,
        pretrend_chi2=chi2, pretrend_df=df, pretrend_p=pval,
        posttrend_chi2=post_chi2, posttrend_df=post_df, posttrend_p=post_p,
        reference=EVENT_REFERENCE,
        n=len(panel), n_clusters=n_clusters,
        n_treated_series=len(first_treated),
        n_cohorts=len(set(first_treated.values())),
        clean_controls=clean_controls,
        mean_pre=mean_pre, mean_post=mean_post,
        mean_contrast=contrast, mean_contrast_se=contrast_se,
    )
