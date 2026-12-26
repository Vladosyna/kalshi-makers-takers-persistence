"""Run docs/analysis_plan.md Addendum 8 and write reports/r2/second_pass.{json,md}.

The work is split into parts that do not depend on each other. Each writes its own
file under data/second_pass/ (gitignored), so parts run side by side and a failed one
is rerun alone:

    python tools/run_second_pass.py                # everything, in order
    python tools/run_second_pass.py --part margin  # one part
    python tools/run_second_pass.py --report       # only merge and render

Every estimator that has a stored result is first run on the stored data and must
return it; `reproduced` in the output holds the largest difference. Nothing here
writes to verdict_lock.json, escalation_run.json, event_study.json, the paper, the
README or the SSRN text.

Needs data/pooled_panel.parquet, data/kmt.db, the tape, and data/market_timing.parquet
(tools/fetch_market_timing.py).
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import numpy as np
import polars as pl

import run_decomposition_v2 as v2
from kalshi_mt.fees.schedule import load_fee_schedule
from kalshi_mt.r1.reconcile import load_frozen_2024_mix
from kalshi_mt.r1.regression import fit_mz_regression
from kalshi_mt.r2 import decomposition_v2 as dv2
from kalshi_mt.r2.decomposition import delta_bar_with_ci
from kalshi_mt.r2.did import fit_did, fit_event_study
from kalshi_mt.r2.horizon import horizon_stratified
from kalshi_mt.r2.maker_margin_sql import maker_margins
from kalshi_mt.r2.regression import fit_all_categories
from kalshi_mt.r2.series_repair import repair_series
from kalshi_mt.r2.verdicts import determine_verdict
from kalshi_mt.store import db
from kalshi_mt.store.last_trades import last_trades
from kalshi_mt.store.parquet import TradeStore
from kalshi_mt.util import PROJECT_ROOT, load_config

REPORTS = PROJECT_ROOT / "reports" / "r2"
WORK = PROJECT_ROOT / "data" / "second_pass"
PRICES = WORK / "clock_prices.parquet"
CONTRACTS = WORK / "contracts.parquet"
TIMING = PROJECT_ROOT / "data" / "market_timing.parquet"
HOUR = 3_600
SIX = ("Sports", "Entertainment", "Climate and Weather", "Politics", "Economics", "Financials")
IS_PRE = pl.col("close_time_epoch") < v2.SPLIT


def stored(name: str) -> dict:
    return json.loads((REPORTS / name).read_text(encoding="utf-8"))


def panels() -> tuple[pl.DataFrame, pl.DataFrame]:
    panel = pl.read_parquet(v2.PANEL)
    catalog = json.loads(v2.CATALOG.read_text(encoding="utf-8"))["series"]
    return panel, repair_series(panel, catalog)


def clean(x):
    """NaN means 'not estimated' in the result classes; JSON has no NaN."""
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [clean(v) for v in x]
    if isinstance(x, float | np.floating):
        return float(x) if math.isfinite(x) else None
    return x.item() if isinstance(x, np.generic) else x


def gap(new, old) -> float:
    """Largest absolute difference over the numbers two results share. A missing
    key or a changed label counts as infinitely far."""
    if isinstance(old, dict):
        return max((gap(new[k], v) if k in new else math.inf for k, v in old.items()), default=0.0)
    if isinstance(old, list):
        return max((gap(a, b) for a, b in zip(new, old, strict=True)), default=0.0)
    if isinstance(old, bool) or not isinstance(old, int | float) or not math.isfinite(old):
        return 0.0 if new == old or (new is None and old != old) else math.inf
    return math.inf if new is None else abs(new - old)


# -- inputs ---------------------------------------------------------------------

def part_prices() -> dict:
    contracts = (pl.read_parquet(v2.PANEL).unique(subset=["ticker"]).sort("ticker")
                 .select("ticker", "close_time_epoch"))
    conn = db.connect_read_only()
    try:
        # Read-only connection, but TEMP tables are allowed on one (store/db.py).
        with db.ticker_scope(conn, contracts["ticker"].to_list()) as scope:
            opened = conn.execute(f"SELECT m.ticker, m.open_time_epoch FROM {scope} s "
                                  "JOIN markets m ON m.ticker = s.ticker").fetchall()
    finally:
        conn.close()
    contracts = contracts.join(
        pl.DataFrame([tuple(r) for r in opened], schema={"ticker": pl.String, "open_epoch": pl.Int64},
                     orient="row"), on="ticker", how="left")
    def after_open(hours: int) -> pl.Expr:
        at = pl.col("open_epoch") + hours * HOUR
        return pl.when(at <= pl.col("close_time_epoch")).then(at)
    refs = contracts.select("ticker", pl.col("close_time_epoch").alias("close"),
                            after_open(24).alias("open_24h"), after_open(72).alias("open_72h"))
    contracts.write_parquet(CONTRACTS)
    prices = last_trades(TradeStore(load_config()["storage"]["parquet_dir"]), refs)
    prices.write_parquet(PRICES)
    # The close ref must give back the panel's own day-0 price.
    day0 = pl.read_parquet(v2.PANEL).filter(pl.col("lookback_day") == 0).select("ticker", "p")
    both = day0.join(prices.filter(pl.col("ref") == "close"), on="ticker", how="full")
    return {"contracts": len(contracts), "no_open_time": int(contracts["open_epoch"].null_count()),
            "refs": {n: int(refs[n].count()) for n in ("open_24h", "open_72h")},
            "priced": dict(prices.group_by("ref").len().sort("ref").iter_rows()),
            "day0_prices_differing_from_panel": int((both["p"] != both["price"]).fill_null(True).sum())}


def clock_panel(ref: str, repaired: pl.DataFrame) -> pl.DataFrame:
    prices = pl.read_parquet(PRICES).filter(pl.col("ref") == ref).select("ticker", "price")
    return (repaired.unique(subset=["ticker"]).drop("p", "count_fp", "taker_outcome_side")
            .join(prices, on="ticker", how="inner").rename({"price": "p"}).sort("ticker"))


# -- A: the missing series ------------------------------------------------------

def _did(which: int) -> dict:
    schedule = load_fee_schedule()
    panel = panels()[which]
    return {name: clean(asdict(fit_did(panel, schedule, clean_controls=flag)))
            for name, flag in (("twfe", False), ("clean_controls", True))}


def part_did_stored() -> dict:
    got = _did(0)
    lock = stored("verdict_lock.json")["maker_fee_did"]
    return {"reproduced": max(gap(got[k], clean(lock[k])) for k in got)}


def part_did_repaired() -> dict:
    return _did(1)


def part_event_stored() -> dict:
    got = clean(asdict(fit_event_study(panels()[0], load_fee_schedule())))
    old = {k: v for k, v in stored("event_study.json").items() if k != "identified"}
    return {"reproduced": gap(got, old)}


def part_event_repaired() -> dict:
    return clean(asdict(fit_event_study(panels()[1], load_fee_schedule())))


def in_scope_without_panel_rows(panel: pl.DataFrame) -> pl.DataFrame:
    """R2 contracts whose every trade is stamped after close_time: in scope and on
    the tape, so in the stored margin, but never on the price panel."""
    have = set(panel["ticker"].unique().to_list())
    conn = db.connect_read_only()
    try:
        rest = [r[0] for r in conn.execute("SELECT ticker FROM pass2_progress") if r[0] not in have]
        with db.ticker_scope(conn, rest) as scope:
            rows = conn.execute(
                f"SELECT m.ticker, m.result, m.series_ticker, m.event_ticker FROM {scope} s JOIN markets m "
                "ON m.ticker = s.ticker WHERE m.in_r2_window = 1 AND m.result IN ('yes', 'no')").fetchall()
        with db.ticker_scope(conn, [r[0] for r in rows], name="_rest") as scope:
            excluded = {r[0] for r in conn.execute(
                f"SELECT u.ticker FROM {scope} s CROSS JOIN universe_log u ON u.ticker = s.ticker "
                "WHERE u.window = 'r2'")}
    finally:
        conn.close()
    return pl.DataFrame([(r[0], float(r[1] == "yes"), r[2], r[2] or r[3].split("-")[0])
                         for r in rows if r[0] not in excluded],
                        schema={"ticker": pl.String, "y": pl.Float64, "stored": pl.String, "repaired": pl.String},
                        orient="row")


def part_margin() -> dict:
    panel, repaired = panels()
    post = lambda p: p.filter(~IS_PRE).unique(subset=["ticker"]).sort("ticker")  # noqa: E731
    markets = post(panel).select("ticker", "y", pl.col("series_ticker").alias("stored")).join(
        post(repaired).select("ticker", pl.col("series_ticker").alias("repaired")), on="ticker")
    old = stored("escalation_run.json")
    store = TradeStore(load_config()["storage"]["parquet_dir"])
    con = store._aggregate_connection()
    con.execute("SET memory_limit = '4GB'")
    con.execute("SET threads = 8")
    markets = pl.concat([markets, in_scope_without_panel_rows(panel)])
    sources = [str(store.base / f"month={m}" / "*.parquet") for m in store.months_on_disk()]
    got = maker_margins(con, sources, markets, load_fee_schedule(), ["stored", "repaired"], old["ribbon"]["rates"])
    s, m = got["stored"], old["maker_margin"]
    if (s["n_maker"], s["n_taker"]) != (m["n_maker_a"], m["n_taker_a"]):
        raise SystemExit(f"fill counts differ from the stored run: {s['n_maker']:,} / {s['n_taker']:,}")
    return {"reproduced": max(*(abs(s[k] - m[k]) for k in ("layer_a", "layer_b", "layer_c")),
                              gap(s["ribbon"], old["ribbon"]["margins"])),
            "rates": old["ribbon"]["rates"], **got}


def _lock_job(job: tuple[int, int | None]) -> tuple[int, int | None, dict]:
    which, bucket = job
    mix = load_frozen_2024_mix(PROJECT_ROOT / "data" / "frozen_2024_mix.json")
    panel = panels()[which]
    if bucket is not None:
        return which, bucket, asdict(horizon_stratified(panel.filter(pl.col("lookback_day") == bucket), mix)[0])
    fits, psi_bar = fit_all_categories(panel), stored("verdict_lock.json")["psi_bar_r1"]
    out = {}
    for b in ("fee", "publication"):
        e = delta_bar_with_ci(fits, mix, boundary=b)
        out[b] = {**asdict(e), "verdict": determine_verdict(e, psi_bar)}
    return which, None, out


def part_lock_checks() -> dict:
    jobs = [(w, b) for b in (None, *range(11)) for w in (0, 1)]
    out: dict[int, dict] = {0: {"by_bucket": {}}, 1: {"by_bucket": {}}}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for which, bucket, result in pool.map(_lock_job, jobs):
            if bucket is None:
                out[which]["delta_bar"] = result
            else:
                out[which]["by_bucket"][bucket] = result
    lock = stored("verdict_lock.json")
    old = {"delta_bar": {b: {**lock["delta_bar"][b], "verdict": lock["verdict"][b]} for b in lock["delta_bar"]},
           "by_bucket": {r["lookback_day"]: r for r in lock["horizon_robustness"]["by_bucket"]}}
    return clean({"reproduced": gap(out[0], old), "stored": out[0], "repaired": out[1]})


# -- B1, C, D and the note's items ----------------------------------------------

def part_b1() -> dict:
    _, repaired = panels()
    contracts = pl.read_parquet(CONTRACTS)
    outcome = repaired.unique(subset=["ticker"]).select("ticker", "y", "close_time_epoch", "category").join(
        contracts.select("ticker", "open_epoch"), on="ticker")
    out = {}
    for ref, hours in (("open_24h", 24), ("open_72h", 72)):
        panel = clock_panel(ref, repaired)
        priced = outcome.with_columns(
            pl.col("ticker").is_in(panel["ticker"].to_list()).alias("priced"),
            (pl.col("open_epoch") + hours * HOUR <= pl.col("close_time_epoch")).alias("open_long_enough"))
        coverage = {}
        for period, cut in (("pre", IS_PRE), ("post", ~IS_PRE)):
            c = priced.filter(cut)
            short, silent = c.filter(~pl.col("open_long_enough")), c.filter(pl.col("open_long_enough") & ~pl.col("priced"))
            used = c.filter(pl.col("priced"))
            coverage[period] = {"contracts": len(c), "used": len(used), "yes_rate_used": used["y"].mean(),
                                "closed_too_soon": len(short), "yes_rate_closed_too_soon": short["y"].mean(),
                                "no_trade_yet": len(silent), "yes_rate_no_trade_yet": silent["y"].mean()}
        decomposition = dv2.decompose_measured(*v2.windows(panel))
        del decomposition["rule_d"]  # Addendum 8, rule 4: no percentage from this pass
        out[ref] = {"decomposition": decomposition,
                    "sports": v2.sports(panel), "coverage": coverage}
    return clean(out)


def part_same_contracts() -> dict:
    """Not in Addendum 8. B1 differs from the panel in the clock AND in the sample,
    because contracts with no trade by then drop out. Here the contracts are B1's and
    only the moment of the price changes."""
    _, repaired = panels()
    b1 = clock_panel("open_24h", repaired)
    ours = pl.col("ticker").is_in(b1["ticker"].to_list())
    kept = repaired.filter(ours)
    near_close = pl.read_parquet(v2.PANEL_24H).filter(ours)
    clocks = {"open_24h": b1, "24h_before_close": near_close,
              "days_1_to_10": kept.filter(pl.col("lookback_day") != 0),
              "day_0": kept.filter(pl.col("lookback_day") == 0)}
    return clean({name: {"pre": _mz(p.filter(IS_PRE)), "post": _mz(p.filter(~IS_PRE))}
                  for name, p in clocks.items()})


def _clock_did(ref: str | None) -> dict:
    _, repaired = panels()
    panel = repaired.filter(pl.col("lookback_day") != 0) if ref is None else clock_panel(ref, repaired)
    return clean(asdict(fit_did(panel, load_fee_schedule(), clean_controls=True)))


def part_did_no_day0() -> dict:
    return _clock_did(None)


def part_did_open_24h() -> dict:
    return _clock_did("open_24h")


def _mz(df: pl.DataFrame) -> dict | None:
    f = fit_mz_regression(df)
    return None if f is None else {"n": f.n, "events": f.n_clusters, "psi": f.psi, "se": f.psi_se,
                                   "ci_lo": f.psi - 1.96 * f.psi_se, "ci_hi": f.psi + 1.96 * f.psi_se}


def part_day0() -> dict:
    day0 = panels()[0].filter(pl.col("lookback_day") == 0)
    low, high = pl.col("p") <= 0.02 + 1e-9, pl.col("p") >= 0.98 - 1e-9
    agrees = (low & (pl.col("y") == 0)) | (high & (pl.col("y") == 1))
    out = {}
    for period, cut in (("pre", IS_PRE), ("post", ~IS_PRE)):
        d = day0.filter(cut)
        extreme = d.filter(low | high)
        out[period] = {
            "n": len(d), "share_extreme": len(extreme) / len(d),
            "share_of_extreme_agreeing": extreme.select(agrees.mean()).item(),
            "all": _mz(d), "extreme": _mz(extreme),
            "middle_5_95": _mz(d.filter((pl.col("p") >= 0.05 - 1e-9) & (pl.col("p") <= 0.95 + 1e-9))),
        }
    return clean(out)


def part_categories() -> dict:
    panel, repaired = panels()
    samples = {"primary": v2.windows(panel),
               "e4a_no_lookback_day_0": v2.windows(panel.filter(pl.col("lookback_day") != 0)),
               "b1_open_24h": v2.windows(clock_panel("open_24h", repaired))}
    out = {}
    for name, (pre, post) in samples.items():
        cells = dv2.build_cells(pre, post)
        at = {c: cells.categories.index(c) for c in SIX}
        def slopes(totals: np.ndarray, at: dict[str, int] = at) -> list[tuple[float, float]]:
            return [(dv2._slope(totals[dv2.PRE][i]), dv2._slope(totals[dv2.POST][i])) for i in at.values()]
        point, rng = np.array(slopes(dv2._totals(cells))), np.random.default_rng(dv2.SEED)
        draws = np.empty((dv2.N_DRAWS, len(SIX)))
        for b in range(dv2.N_DRAWS):
            mult = np.bincount(rng.integers(0, cells.n_events, cells.n_events), minlength=cells.n_events)
            s = np.array(slopes(dv2._totals(cells, mult.astype(float))))
            draws[b] = s[:, 1] - s[:, 0]
        lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
        out[name] = {c: {"psi_pre": point[i, 0], "psi_post": point[i, 1], "change": point[i, 1] - point[i, 0],
                         "ci_lo": lo[i], "ci_hi": hi[i]} for i, c in enumerate(SIX)}
    return clean(out)


# -- B2 and B3: metadata --------------------------------------------------------

def part_metadata() -> dict:
    _, repaired = panels()
    contracts = repaired.unique(subset=["ticker"]).select("ticker", "category", "close_time_epoch", "y")
    epoch = lambda c: pl.col(c).str.to_datetime(time_zone="UTC", strict=False, format=None).dt.epoch("s")  # noqa: E731
    timing = pl.read_parquet(TIMING).select(
        "ticker", "can_close_early", "early_close_condition", epoch("close_time").alias("api_close"),
        epoch("expected_expiration_time").alias("expected"), epoch("latest_expiration_time").alias("latest"),
        epoch("occurrence_datetime").alias("occurred"))
    day0 = pl.read_parquet(PRICES).filter(pl.col("ref") == "close").select("ticker", pl.col("trade_epoch"))
    c = contracts.join(timing, on="ticker", how="left").join(day0, on="ticker", how="left").with_columns(
        (pl.col("close_time_epoch") < pl.col("expected") - 24 * HOUR).alias("early"),
        (pl.col("close_time_epoch") < pl.col("latest") - 24 * HOUR).alias("before_latest"),
        ((pl.col("close_time_epoch") - pl.col("expected")) / HOUR).alias("hours_after_expected"))
    rows = repaired.join(c.select("ticker", "can_close_early", "early"), on="ticker", how="left")
    could_not = ~pl.col("can_close_early")
    not_early = could_not | ~pl.col("early")

    def one(cc: pl.DataFrame, rr: pl.DataFrame) -> dict:
        known, e, rest = cc.filter(pl.col("early").is_not_null()), cc.filter(pl.col("early")), cc.filter(~pl.col("early"))
        occ = cc.filter(pl.col("occurred").is_not_null() & pl.col("trade_epoch").is_not_null())
        q = known["hours_after_expected"]
        slopes = {}
        for name, keep in (("could_not_close_early", could_not), ("not_closed_early", not_early), ("closed_early", pl.col("early"))):
            sub = rr.filter(keep)
            slopes[name] = {"contracts": sub["ticker"].n_unique(), "with_day_0": _mz(sub),
                            "without_day_0": _mz(sub.filter(pl.col("lookback_day") != 0))}
        return {
            "contracts": len(cc), "with_metadata": int(cc["can_close_early"].count()),
            "share_can_close_early": cc["can_close_early"].mean(),
            "share_closed_early": known["early"].mean(),
            "share_closed_24h_before_latest": cc["before_latest"].mean(),
            "yes_rate_closed_early": e["y"].mean(), "yes_rate_rest": rest["y"].mean(),
            "mean_day0_price_check_close_moved": int((cc["api_close"] != cc["close_time_epoch"]).sum()),
            "hours_close_after_expected": {f"p{int(x * 100)}": q.quantile(x) for x in (0.05, 0.25, 0.5, 0.75, 0.95)},
            "psi": slopes,
            "occurrence": {"with_field": len(occ), "share_with_field": len(occ) / len(cc) if len(cc) else None,
                           "share_day0_traded_after": (occ["trade_epoch"] > occ["occurred"]).mean(),
                           "share_field_equals_close": (occ["occurred"] == occ["close_time_epoch"]).mean(),
                           "share_field_equals_expected": (occ["occurred"] == occ["expected"]).mean(),
                           "median_hours_close_after_field": ((occ["close_time_epoch"] - occ["occurred"]) / HOUR).median()},
        }

    out = {}
    sport = pl.col("category") == "Sports"
    for period, cut in (("pre", IS_PRE), ("post", ~IS_PRE)):
        out[period] = one(c.filter(cut), rows.filter(cut))
        out[f"{period}_sports"] = one(c.filter(cut & sport), rows.filter(cut & sport))
    return clean(out)


# -- orchestration --------------------------------------------------------------

PARTS = {name[5:]: fn for name, fn in list(globals().items()) if name.startswith("part_")}
# `prices` feeds the others. The regressions each hold a 1.3M x 125 design matrix and
# several copies of it, so on a 28 GB machine they run alone.
STAGES = [["prices"], ["margin", "lock_checks"], ["b1", "same_contracts", "day0", "categories", "metadata"],
          ["did_stored"], ["did_repaired"], ["event_stored"], ["event_repaired"],
          ["did_no_day0", "did_open_24h"]]


def run_part(name: str) -> None:
    t0 = time.time()
    result = PARTS[name]()
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / f"{name}.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"  {name}: {time.time() - t0:.0f}s"
          + (f", reproduces the stored result to {result['reproduced']:.1e}" if "reproduced" in result else ""),
          flush=True)


def run_all() -> None:
    env = {**os.environ, "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4", "PYTHONIOENCODING": "utf-8"}
    for stage in STAGES:
        running = [subprocess.Popen([sys.executable, __file__, "--part", p], env=env) for p in stage]
        codes = [p.wait() for p in running]  # wait for all, even after a failure
        if any(codes):
            raise SystemExit(f"a part failed in {stage}")


def report() -> None:
    from second_pass_report import render  # only needed here; a part must not depend on it

    parts = {n: json.loads((WORK / f"{n}.json").read_text(encoding="utf-8")) for n in PARTS}
    # When each part was computed, not when the report was rendered: a part file is
    # written once, at the end of its run.
    finished = {n: datetime.fromtimestamp((WORK / f"{n}.json").stat().st_mtime, UTC).isoformat(timespec="seconds")
                for n in PARTS}
    merged = {"specification": "docs/analysis_plan.md Addendum 8 and its note of 2026-12-26",
              "status": "post hoc; specification pushed before parts A to C were computed",
              "computed_ts": max(finished.values()), "part_computed_ts": finished, **parts}
    (REPORTS / "second_pass.json").write_text(json.dumps(merged, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    old = {n: stored(f"{n}.json") for n in ("verdict_lock", "event_study", "escalation_run", "decomposition_v2")}
    (REPORTS / "second_pass.md").write_text(render(merged, old), encoding="utf-8")
    print("written reports/r2/second_pass.json and second_pass.md")


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    if "--part" in sys.argv:
        run_part(sys.argv[sys.argv.index("--part") + 1])
    else:
        if "--report" not in sys.argv:
            run_all()
        report()
