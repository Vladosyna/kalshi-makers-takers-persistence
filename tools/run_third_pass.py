"""Run docs/analysis_plan.md Addendum 9 and write reports/r2/third_pass.{json,md}.

Built like tools/run_second_pass.py: independent parts, each with its own file under
data/third_pass/ (gitignored), then one merge.

    python tools/fetch_open_quotes.py             # the quote sample, about 40 minutes
    python tools/run_third_pass.py                # everything else, in order
    python tools/run_third_pass.py --part prices  # one part
    python tools/run_third_pass.py --report       # only merge and render

Needs what the second pass needs, plus its own cached outputs. Writes nothing to the
locked files, the paper, the README or the SSRN text.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import polars as pl

import run_decomposition_v2 as v2
import run_second_pass as second
from kalshi_mt.fees.schedule import load_fee_schedule
from kalshi_mt.r1.reconcile import load_frozen_2024_mix
from kalshi_mt.r1.regression import fit_mz_regression
from kalshi_mt.r2 import decomposition_v2 as dv2
from kalshi_mt.r2.decomposition import delta_bar_with_ci
from kalshi_mt.r2.did import fit_did, fit_event_study
from kalshi_mt.r2.paired import Slopes, paired_slopes
from kalshi_mt.r2.regression import fit_all_categories
from kalshi_mt.r2.verdicts import determine_verdict
from kalshi_mt.store.last_trades import last_trades
from kalshi_mt.store.parquet import TradeStore
from kalshi_mt.util import PROJECT_ROOT, load_config

REPORTS = PROJECT_ROOT / "reports" / "r2"
WORK = PROJECT_ROOT / "data" / "third_pass"
PRICES, CONTRACTS, QUOTES = WORK / "prices.parquet", WORK / "contracts.parquet", WORK / "open_quotes.parquet"
HOUR, IS_PRE, clean, stored = second.HOUR, second.IS_PRE, second.clean, second.stored
SPORT = pl.col("category") == "Sports"
CLOSE = v2.CLOSE
SPORT_WINDOWS = {"sports_pre": CLOSE < v2.SPLIT, "sports_post": CLOSE >= v2.SPLIT,
                 "sports_may_to_7sep_2025": (CLOSE >= v2.SPLIT) & (CLOSE < v2.PUBLICATION),
                 "sports_from_8sep_2025": CLOSE >= v2.PUBLICATION}


# -- inputs ---------------------------------------------------------------------

def epoch(col: str) -> pl.Expr:
    return pl.col(col).str.to_datetime(time_zone="UTC", strict=False, format=None).dt.epoch("s")


def part_prices() -> dict:
    timing = pl.read_parquet(second.TIMING).select(
        "ticker", epoch("expected_expiration_time").alias("expected"),
        epoch("latest_expiration_time").alias("latest"), epoch("settlement_ts").alias("settled"))
    c = (pl.read_parquet(second.CONTRACTS).join(timing, on="ticker", how="left")
         .with_columns((pl.col("expected") - 24 * HOUR).alias("t_s")).sort("ticker"))
    c.write_parquet(CONTRACTS)
    opened_by = pl.col("open_epoch") <= pl.col("t_s")
    s1 = pl.when(opened_by & (pl.col("t_s") <= CLOSE)).then("t_s")
    s2 = pl.when(opened_by).then(pl.min_horizontal("t_s", "close_time_epoch"))
    day = pl.col("open_epoch") + 24 * HOUR
    open_24h = pl.when(day <= CLOSE).then(day)
    refs = c.select("ticker", s1.alias("s1"), s2.alias("s2"),
                    open_24h.alias("open_24h_yes"), open_24h.alias("open_24h_no"),
                    s1.alias("s1_yes"), s1.alias("s1_no"))
    prices = last_trades(TradeStore(load_config()["storage"]["parquet_dir"]), refs,
                         sides={n: n.rsplit("_", 1)[1] for n in refs.columns if n.endswith(("_yes", "_no"))})
    prices.write_parquet(PRICES)
    # Where S1 has a price, S2 has the same one. And the later of the two sides is the
    # second pass's own last trade at 24 hours after open.
    wide = prices.pivot(on="ref", index="ticker", values="trade_epoch")
    old = pl.read_parquet(second.PRICES).filter(pl.col("ref") == "open_24h").select("ticker", pl.col("trade_epoch").alias("old"))
    later = wide.with_columns(pl.max_horizontal("open_24h_yes", "open_24h_no").alias("later")).drop_nulls("later")
    both = old.join(later, on="ticker", how="full")
    return {"contracts": len(c), "no_scheduled_time": int(c["expected"].null_count()),
            "refs": {n: int(refs[n].count()) for n in ("s1", "s2")},
            "priced": dict(prices.group_by("ref").len().sort("ref").iter_rows()),
            "s1_instants_differing_from_s2": int((wide["s1"] != wide["s2"]).fill_null(False).sum()),
            "open_24h_instants_differing_from_second_pass": int((both["old"] != both["later"]).fill_null(True).sum())}


def with_price(prices: pl.DataFrame, repaired: pl.DataFrame) -> pl.DataFrame:
    """The repaired panel's contract columns with one price each."""
    return (repaired.unique(subset=["ticker"]).drop("p", "count_fp", "taker_outcome_side")
            .join(prices.select("ticker", "p"), on="ticker", how="inner").sort("ticker"))


def ref_prices(ref: str) -> pl.DataFrame:
    return pl.read_parquet(PRICES).filter(pl.col("ref") == ref).select(
        "ticker", pl.col("price").alias("p"), "trade_epoch")


def clock(name: str, repaired: pl.DataFrame) -> pl.DataFrame:
    """The panels behind every row of the final table."""
    if name == "e4a_no_lookback_day_0":
        return pl.read_parquet(v2.PANEL).filter(pl.col("lookback_day") != 0)
    if name == "e4b_24h_before_close":
        return pl.read_parquet(v2.PANEL_24H)
    if name == "primary":
        return pl.read_parquet(v2.PANEL)
    if name in ("open_24h", "open_72h"):
        return second.clock_panel(name, repaired)
    return with_price(ref_prices(name), repaired)


def cuts(panel: pl.DataFrame, prefix: str = "") -> dict[str, pl.DataFrame]:
    pre, post = v2.windows(panel)
    sports = pl.concat([pre, post]).filter(SPORT)
    return {f"{prefix}pre": pre, f"{prefix}post": post,
            **{prefix + k: sports.filter(w) for k, w in SPORT_WINDOWS.items()}}


def sports_block(s: Slopes, prefix: str = "") -> dict:
    return {**{k: s.level(prefix + k) for k in SPORT_WINDOWS},
            "change": s.difference(prefix + "sports_post", prefix + "sports_pre")}


def decomposed(panel: pl.DataFrame) -> dict:
    out = dv2.decompose_measured(*v2.windows(panel))
    del out["rule_d"], out["categories"]  # reading rule 6: no percentage from this pass
    return out


# -- A: the scheduled clock -----------------------------------------------------

def part_field_check() -> dict:
    c = pl.read_parquet(CONTRACTS).drop_nulls("expected")
    near = lambda col: ((pl.col("expected") - pl.col(col)).abs() <= 60)  # noqa: E731
    sets = {"closed_on_an_odd_second": CLOSE % 60 != 0,
            "closed_24h_before_latest": CLOSE < pl.col("latest") - 24 * HOUR,
            "all": pl.lit(True)}
    out = {}
    for period, cut in (("pre", IS_PRE), ("post", ~IS_PRE)):
        out[period] = {}
        for name, keep in sets.items():
            d = c.filter(cut & keep)
            out[period][name] = {
                "contracts": len(d), "share_equal_to_close": d.select(near("close_time_epoch").mean()).item(),
                "share_equal_to_settlement": d.select(near("settled").mean()).item(),
                "share_on_a_whole_minute": d.select((pl.col("expected") % 60 == 0).mean()).item()}
    return clean(out)


def part_coverage() -> dict:
    _, repaired = second.panels()
    y = repaired.unique(subset=["ticker"]).select("ticker", "y", "category")
    c = pl.read_parquet(CONTRACTS).join(y, on="ticker")
    for ref in ("s1", "s2"):
        c = c.join(ref_prices(ref).select("ticker", pl.col("trade_epoch").alias(f"{ref}_at")), on="ticker", how="left")
    scheduled, opened, open_still = pl.col("t_s").is_not_null(), pl.col("open_epoch") <= pl.col("t_s"), pl.col("t_s") <= CLOSE
    out = {}
    for period, cut in (("pre", IS_PRE), ("post", ~IS_PRE), ("pre_sports", IS_PRE & SPORT), ("post_sports", ~IS_PRE & SPORT)):
        d = c.filter(cut)
        groups = {"no_scheduled_time": ~scheduled, "opened_after_t_s": scheduled & ~opened,
                  "s1_used": pl.col("s1_at").is_not_null(), "s2_used": pl.col("s2_at").is_not_null(),
                  "s2_not_s1": scheduled & opened & ~open_still & pl.col("s2_at").is_not_null(),
                  "no_trade_by_t_s": scheduled & opened & open_still & pl.col("s1_at").is_null()}
        used = d.filter(groups["s1_used"])
        out[period] = {"contracts": len(d), **{k: {"contracts": len(d.filter(g)), "yes_rate": d.filter(g)["y"].mean()}
                                               for k, g in groups.items()},
                       "s1_median_trade_age_hours": ((used["t_s"] - used["s1_at"]) / HOUR).median(),
                       "s1_median_hours_to_close": ((used["close_time_epoch"] - used["t_s"]) / HOUR).median()}
    return clean(out)


def _decompose_clock(name: str) -> dict:
    return decomposed(clock(name, second.panels()[1]))


def part_scheduled() -> dict:
    with ProcessPoolExecutor(max_workers=2) as pool:
        return clean(dict(zip(("s1", "s2"), pool.map(_decompose_clock, ("s1", "s2")), strict=True)))


ALL_CLOCKS = ("primary", "e4a_no_lookback_day_0", "e4b_24h_before_close", "open_24h", "open_72h", "s1", "s2")


def part_sports() -> dict:
    """Sports on every clock, all intervals from the same bootstrap."""
    _, repaired = second.panels()
    out = {name: sports_block(paired_slopes(cuts(clock(name, repaired)))) for name in ALL_CLOCKS}
    v2_sports, b1 = stored("decomposition_v2.json")["sports"], stored("second_pass.json")["b1"]
    old = {"primary": v2_sports["full_panel"], "e4a_no_lookback_day_0": v2_sports["no_lookback_day_0"],
           "e4b_24h_before_close": v2_sports["24h_before_close"], "open_24h": b1["open_24h"]["sports"],
           "open_72h": b1["open_72h"]["sports"]}
    out["reproduced"] = max(abs(out[c][f"sports_{w}"]["point"] - o[w]["psi"]) for c, o in old.items()
                            for w in ("pre", "post", "may_to_7sep_2025", "from_8sep_2025"))
    return clean(out)


# -- B: noise -------------------------------------------------------------------

def compare(prices: pl.DataFrame, repaired: pl.DataFrame, names: tuple[str, str]) -> dict:
    """`prices`: ticker and two price columns. Everything Addendum 9 B asks of two
    prices on the same contracts; the difference is second minus first."""
    base, other = (with_price(prices.select("ticker", pl.col(n).alias("p")), repaired) for n in names)
    s = paired_slopes({**cuts(base, "a:"), **cuts(other, "b:")})
    out = {"contracts": len(base)}
    for key, panel, prefix in ((names[0], base, "a:"), (names[1], other, "b:")):
        out[key] = {"decomposition": decomposed(panel), "sports": sports_block(s, prefix),
                    "pre": s.level(prefix + "pre"), "post": s.level(prefix + "post"),
                    "var_p": {k: float((d["p"] * 100).var()) for k, d in cuts(panel).items()}}
    out["difference"] = {k: s.difference(f"b:{k}", f"a:{k}") for k in cuts(base)}
    return out


def _two_sided(ref: str) -> dict:
    _, repaired = second.panels()
    yes, no = ref_prices(f"{ref}_yes"), ref_prices(f"{ref}_no")
    last = pl.read_parquet(second.PRICES).filter(pl.col("ref") == ref).select(
        "ticker", pl.col("price").alias("last"), pl.col("trade_epoch").alias("last_at")) if ref == "open_24h" else (
        ref_prices(ref).rename({"p": "last", "trade_epoch": "last_at"}))
    c = pl.read_parquet(CONTRACTS)
    at = pl.col("open_epoch") + 24 * HOUR if ref == "open_24h" else pl.col("t_s")
    j = (yes.join(no, on="ticker", suffix="_no").join(last, on="ticker")
         .join(c.select("ticker", "close_time_epoch", at.alias("clock")), on="ticker")
         .join(repaired.unique(subset=["ticker"]).select("ticker", "category"), on="ticker")
         .with_columns(((pl.col("p") + pl.col("p_no")) / 2).alias("two_sided")))
    out = compare(j, repaired, ("last", "two_sided"))
    age = lambda col: ((pl.col("clock") - pl.col(col)) / HOUR).median()  # noqa: E731
    out["sides"] = {}
    for name, cut in (("pre", IS_PRE), ("post", ~IS_PRE), ("sports_pre", IS_PRE & SPORT), ("sports_post", ~IS_PRE & SPORT)):
        d = j.filter(cut)
        gap = (pl.col("p") - pl.col("p_no")) * 100
        newer, older = pl.max_horizontal("trade_epoch", "trade_epoch_no"), pl.min_horizontal("trade_epoch", "trade_epoch_no")
        out["sides"][name] = {"contracts": len(d), **d.select(
            gap.mean().alias("mean_gap_cents"), gap.median().alias("median_gap_cents"),
            (gap < 0).mean().alias("share_gap_negative"),
            # Averaging an older and a newer price makes psi positive with no bias in
            # either (Addendum 9, note). At most this much, if the whole gap between
            # the two sides were price movement and none of it spread.
            ((gap ** 2).mean() / 4 / ((pl.col("two_sided") * 100).var())).alias("averaging_push_at_most"),
            age("trade_epoch").alias("median_age_yes_hours"), age("trade_epoch_no").alias("median_age_no_hours"),
            ((pl.col("clock") - newer) / HOUR).median().alias("median_age_newer_hours"),
            ((pl.col("clock") - older) / HOUR).median().alias("median_age_older_hours"),
            (pl.col("trade_epoch") >= pl.col("trade_epoch_no")).mean().alias("share_last_trade_yes_taker"),
        ).to_dicts()[0]}
    return out


def part_two_sided() -> dict:
    with ProcessPoolExecutor(max_workers=2) as pool:
        return clean(dict(zip(("open_24h", "s1"), pool.map(_two_sided, ("open_24h", "s1")), strict=True)))


def part_quotes() -> dict:
    _, repaired = second.panels()
    last = pl.read_parquet(second.PRICES).filter(pl.col("ref") == "open_24h").select(
        "ticker", pl.col("price").alias("last"), "trade_epoch")
    q = (pl.read_parquet(QUOTES).join(last, on="ticker")
         .join(pl.read_parquet(CONTRACTS).select("ticker", "close_time_epoch"), on="ticker")
         .join(repaired.unique(subset=["ticker"]).select("ticker", "category"), on="ticker")
         .with_columns(((pl.col("bid") + pl.col("ask")) / 2).alias("midpoint"),
                       ((pl.col("ask") - pl.col("bid")) * 100).alias("spread")))
    quoted = q.drop_nulls("midpoint")
    eps = 1e-9
    main = quoted.filter((pl.col("bid") >= 0.01 - eps) & (pl.col("ask") <= 0.99 + eps))
    two = ref_prices("open_24h_yes").join(ref_prices("open_24h_no"), on="ticker", suffix="_no").select(
        "ticker", ((pl.col("p") + pl.col("p_no")) / 2).alias("two_sided"))
    out = {}
    for name, d in (("both_sides", main), ("all_quotes", quoted), ("spread_10c", main.filter(pl.col("spread") <= 10 + 1e-6))):
        out[name] = compare(d, repaired, ("last", "midpoint"))
        out[name]["book"] = {p: {"contracts": len(x), **x.select(
            pl.col("spread").median().alias("median_spread_cents"), pl.col("spread").mean().alias("mean_spread_cents"),
            (pl.col("last") >= pl.col("ask") - eps).mean().alias("share_last_at_or_above_ask"),
            (pl.col("last") <= pl.col("bid") + eps).mean().alias("share_last_at_or_below_bid"),
            ((pl.col("clock") - pl.col("trade_epoch")) / HOUR).median().alias("median_age_last_trade_hours"),
            ((pl.col("clock") - pl.col("quote_epoch")) / HOUR).median().alias("median_age_quote_hours"),
        ).to_dicts()[0]} for p, x in (("pre", d.filter(IS_PRE)), ("post", d.filter(~IS_PRE)))}
    # Where the two-sided price exists too: how far each is from the quoted midpoint,
    # and whether the quotes agree with it (rule 2; Addendum 9, note).
    near = main.join(two, on="ticker")
    out["two_sided_against_midpoint"] = compare(near, repaired, ("midpoint", "two_sided"))
    out["distance_to_midpoint_cents"] = {p: {"contracts": len(x), **x.select(
        ((pl.col("last") - pl.col("midpoint")).abs() * 100).mean().alias("last"),
        ((pl.col("two_sided") - pl.col("midpoint")).abs() * 100).mean().alias("two_sided")).to_dicts()[0]}
        for p, x in (("pre", near.filter(IS_PRE)), ("post", near.filter(~IS_PRE)))}
    out["sample"] = {p: {"asked": len(x), "with_quote": int(x["midpoint"].count())}
                     for p, x in (("pre", q.filter(IS_PRE)), ("post", q.filter(~IS_PRE)))}
    return clean(out)


# -- C and D --------------------------------------------------------------------

def part_did_s1() -> dict:
    return clean(asdict(fit_did(clock("s1", second.panels()[1]), load_fee_schedule(), clean_controls=True)))


def part_event_contrast() -> dict:
    got = clean(asdict(fit_event_study(second.panels()[1], load_fee_schedule())))
    old = stored("second_pass.json")["event_repaired"]
    est, se = got["mean_contrast"], got["mean_contrast_se"]
    return {"reproduced": second.gap({k: got[k] for k in old}, old),
            **{k: got[k] for k in ("mean_pre", "mean_post", "posttrend_p", "pretrend_p")},
            "point": est, "se": se, "ci_lo": est - 1.96 * se, "ci_hi": est + 1.96 * se}


def part_publication() -> dict:
    _, repaired = second.panels()
    mix = load_frozen_2024_mix(PROJECT_ROOT / "data" / "frozen_2024_mix.json")
    out = {}
    # all_prices repeats the second pass's estimate, to show which category carries it.
    for name in ("all_prices", "no_day_0", "open_24h", "s1"):
        panel = {"all_prices": lambda: repaired, "no_day_0": lambda: repaired.filter(pl.col("lookback_day") != 0)}.get(
            name, lambda n=name: clock(n, repaired))()
        between = panel.filter((CLOSE >= v2.SPLIT) & (CLOSE < v2.PUBLICATION))
        cells = {c: d for (c,), d in between.group_by("category")}
        fits = fit_all_categories(panel)
        e = delta_bar_with_ci(fits, mix, boundary="publication")
        base = fit_mz_regression(v2.windows(panel)[0])
        out[name] = {**asdict(e), "psi_bar_r1": base.psi, "psi_bar_r1_se": base.psi_se,
                     "label": determine_verdict(e, base.psi) if base.psi > 0 else None,
                     "frozen_weight_covered": sum(mix.get(c, 0.0) for c in fits),
                     "categories": {c: {"weight": mix.get(c, 0.0), "delta": f.publication.delta, "se": f.publication.delta_se,
                                        "contribution": mix.get(c, 0.0) * f.publication.delta,
                                        "contracts_between": cells[c]["ticker"].n_unique() if c in cells else 0,
                                        "events_between": cells[c]["event_ticker"].n_unique() if c in cells else 0}
                                    for c, f in fits.items() if mix.get(c, 0.0) > 0}}
    old = stored("second_pass.json")["lock_checks"]["repaired"]["delta_bar"]["publication"]
    out["reproduced"] = second.gap(clean({k: out["all_prices"][k] for k in ("delta_bar", "ci_lo", "ci_hi")}),
                                   {k: old[k] for k in ("delta_bar", "ci_lo", "ci_hi")})
    return clean(out)


# -- orchestration --------------------------------------------------------------

PARTS = {name[5:]: fn for name, fn in list(globals().items()) if name.startswith("part_")}
# The regressions over the whole panel run alone: see run_second_pass.STAGES.
STAGES = [["prices"], ["field_check", "coverage", "scheduled"], ["sports", "two_sided"], ["quotes", "publication"],
          ["did_s1"], ["event_contrast"]]


def run_part(name: str) -> None:
    t0 = time.time()
    result = PARTS[name]()
    (WORK / f"{name}.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"  {name}: {time.time() - t0:.0f}s", flush=True)


def run_all() -> None:
    env = {**os.environ, "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4", "PYTHONIOENCODING": "utf-8"}
    for stage in STAGES:
        running = [subprocess.Popen([sys.executable, __file__, "--part", p], env=env) for p in stage]
        codes = [p.wait() for p in running]  # wait for all, even after a failure
        if any(codes):
            raise SystemExit(f"a part failed in {stage}")


def report() -> None:
    from third_pass_report import render  # only needed here; a part must not depend on it

    parts = {n: json.loads((WORK / f"{n}.json").read_text(encoding="utf-8")) for n in PARTS}
    finished = {n: datetime.fromtimestamp((WORK / f"{n}.json").stat().st_mtime, UTC).isoformat(timespec="seconds")
                for n in PARTS}
    merged = {"specification": "docs/analysis_plan.md Addendum 9",
              "status": "post hoc; specification pushed (cd3d6a2) before any part was computed; last analysis pass",
              "computed_ts": max(finished.values()), "part_computed_ts": finished, **parts}
    (REPORTS / "third_pass.json").write_text(json.dumps(merged, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    old = {n: stored(f"{n}.json") for n in ("verdict_lock", "decomposition_v2", "second_pass")}
    (REPORTS / "third_pass.md").write_text(render(merged, old), encoding="utf-8")
    print("written reports/r2/third_pass.json and third_pass.md")


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    if "--part" in sys.argv:
        run_part(sys.argv[sys.argv.index("--part") + 1])
    else:
        if "--report" not in sys.argv:
            run_all()
        report()
