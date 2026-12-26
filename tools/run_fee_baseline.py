"""The fee regression with its baseline, on four clocks (docs/analysis_plan.md Addendum 10).

    python tools/run_fee_baseline.py            # fits, then the report
    python tools/run_fee_baseline.py --report   # only rebuild the report

`fit_did(clean_controls=True)`, reported until now as the difference-in-differences,
drops the prices charged series have while they are not charged. This runs the fit
that keeps them, fixed in Addendum 3, on the panels of the second and third passes,
and describes how far the baseline comes from the series that were later charged.

Needs data/ from run_second_pass.py and run_third_pass.py. Writes
reports/r2/fee_baseline.json and .md.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import polars as pl

import run_second_pass as second
import run_third_pass as third
from kalshi_mt.fees.schedule import load_fee_schedule
from kalshi_mt.r2.did import fit_did, treated_flags
from kalshi_mt.store import db
from kalshi_mt.util import PROJECT_ROOT

REPORTS = PROJECT_ROOT / "reports" / "r2"
WORK = PROJECT_ROOT / "data" / "fee_baseline"
# The two large panels run alone: each design matrix takes more than a gigabyte.
CLOCKS = ["all_prices", "no_day_0", "open_24h", "s1"]
STAGES = [["all_prices", "printed_lists"], ["no_day_0"], ["open_24h", "s1"]]


def panel(name: str) -> pl.DataFrame:
    _, repaired = second.panels()
    if name == "all_prices":
        return repaired
    if name == "no_day_0":
        return repaired.filter(pl.col("lookback_day") != 0)
    return third.clock(name, repaired)


def baseline(p: pl.DataFrame, schedule: dict) -> dict:
    """Where the baseline rows of the charged series come from. Per series: prices
    before its first charged one, prices after it left the list, charged prices."""
    now, ever = treated_flags(p, schedule)
    rows = p.select("series_ticker", "close_time_epoch").with_columns(
        pl.Series("now", now == 1.0), pl.Series("ever", ever == 1.0)).filter("ever")
    first = pl.col("close_time_epoch").filter(pl.col("now")).min().over("series_ticker")
    before = ~pl.col("now") & (pl.col("close_time_epoch") < first)
    s = (rows.with_columns(before.alias("before"), (~pl.col("now") & ~before).alias("left"))
         .group_by("series_ticker").agg(pl.col("before", "left", "now").sum())
         .rename({"now": "charged"}).sort("charged", "series_ticker", descending=[True, False]))
    charged, had = s["charged"].sum(), s.filter(pl.col("before") > 0)
    return {
        "charged_series": len(s), "series_with_prices_before": len(had),
        "charged_prices": charged, "charged_prices_from_those_series": had["charged"].sum(),
        "share_from_those_series": had["charged"].sum() / charged,
        "baseline_prices": s["before"].sum() + s["left"].sum(),
        "baseline_before_first_charge": s["before"].sum(), "baseline_after_leaving": s["left"].sum(),
        "series_that_left": len(s.filter(pl.col("left") > 0)),
        "never_charged_prices": int((ever == 0.0).sum()), "by_series": s.to_dicts(),
    }


def printed_lists() -> dict:
    """What share of markets the printed fee lists reached. The paper quotes these
    shares; tools/measure_maker_fee_treatment.py only prints them, by month."""
    day = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=UTC).timestamp())  # noqa: E731
    windows = {"first_list_alone": ("2025-05-13", "2025-06-05"), "first_two_lists": ("2025-05-13", "2025-07-08"),
               "through_17_sep": ("2025-05-13", "2025-09-18")}
    conn = db.connect_read_only()
    try:
        rows = conn.execute(
            "SELECT series_ticker, close_time_epoch, volume_fp FROM markets INDEXED BY idx_markets_close_time "
            "WHERE close_time_epoch >= ? AND close_time_epoch < ? AND in_r2_window = 1 AND volume_fp >= 1000 "
            "AND (close_time_epoch - open_time_epoch) >= 86400",
            (day("2025-05-13"), day("2025-09-18"))).fetchall()
    finally:
        conn.close()
    m = pl.DataFrame([tuple(r) for r in rows], orient="row", schema={
        "series_ticker": pl.String, "close_time_epoch": pl.Int64, "volume": pl.Float64})
    m = m.with_columns(pl.Series("charged", treated_flags(m, load_fee_schedule())[0] == 1.0))
    catalog = json.loads((PROJECT_ROOT / "data" / "series_fee_catalog.json").read_text(encoding="utf-8"))
    out = {"filters": "volume and duration only", "series_in_fee_catalog": len(catalog["series"]),
           "markets_without_a_series": m["series_ticker"].null_count()}
    for name, (start, end) in windows.items():
        d = m.filter((pl.col("close_time_epoch") >= day(start)) & (pl.col("close_time_epoch") < day(end)))
        out[name] = {"closed_from": start, "closed_before": end, "markets": len(d),
                     "share_of_markets": d["charged"].mean(),
                     "share_of_volume": d.filter("charged")["volume"].sum() / d["volume"].sum()}
    return out


def run_part(name: str) -> None:
    t0 = time.time()
    if name == "printed_lists":
        out = printed_lists()
    else:
        p, schedule = panel(name), load_fee_schedule()
        out = {**second.clean(asdict(fit_did(p, schedule))), "baseline": baseline(p, schedule)}
    (WORK / f"{name}.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"  {name}: {time.time() - t0:.0f}s", flush=True)


def run_all() -> None:
    env = {**os.environ, "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4", "PYTHONIOENCODING": "utf-8"}
    for stage in STAGES:
        running = [subprocess.Popen([sys.executable, __file__, "--part", c], env=env) for c in stage]
        codes = [r.wait() for r in running]  # wait for all, even after a failure
        if any(codes):
            raise SystemExit(f"a part failed in {stage}")


RELEASES = ("KXCPI", "KXCPIYOY", "KXU3", "KXPAYROLLS")
NAMES = {"all_prices": "Standard sample (all prices)", "no_day_0": "Without lookback day 0",
         "open_24h": "24h after open", "s1": "S1, 24h before scheduled end, still open"}


def render(m: dict) -> str:
    fits, contrast, lists = m["difference_in_differences"], m["within_month_contrast"], m["printed_lists"]
    iv = lambda v: f"{v['delta_did']:+.4f} [{v['delta_did_ci_lo']:+.4f}, {v['delta_did_ci_hi']:+.4f}]".replace("-", "−")  # noqa: E731
    num = lambda x, spec: f"{x:{spec}}".replace("-", "−")  # noqa: E731
    base = {c: fits[c]["baseline"] for c in CLOCKS}

    def overlap(b: dict) -> float:
        return sum(min(s["before"] / b["baseline_prices"], s["charged"] / b["charged_prices"]) for s in b["by_series"])

    all_, s1 = fits["all_prices"], fits["s1"]
    # The sentences below were written for these results; a rerun that changes them must not reuse the text.
    holds = {c: [x for x in (-0.025, 0.0, 0.025) if fits[c]["delta_did_ci_lo"] <= x <= fits[c]["delta_did_ci_hi"]] for c in CLOCKS}
    if holds != {"all_prices": [0.0, 0.025], "no_day_0": [0.0, 0.025], "open_24h": [-0.025, 0.0, 0.025], "s1": [-0.025, 0.0, 0.025]}:
        raise SystemExit(f"the report's wording no longer fits the intervals: {holds}")
    b = base["all_prices"]
    none = b["charged_series"] - b["series_with_prices_before"]
    top = sorted(b["by_series"], key=lambda s: -s["before"])[:5]
    charged_top = b["by_series"][:5]
    releases = lambda k, total: sum(s[k] for s in b["by_series"] if s["series_ticker"] in RELEASES) / b[total]  # noqa: E731
    shown = top + [s for s in charged_top if s not in top]
    return """# The fee estimate, with its baseline

Specification: [`docs/analysis_plan.md`](../../docs/analysis_plan.md), Addendum 10, pushed (125eefb) before the three new
fits. A correction of a mislabeled estimator, not a new pass. Full output: [`fee_baseline.json`](fee_baseline.json).
`verdict_lock.json` is unchanged.

δ is the change in the slope ψ of (Y−P) on P while a series is charged a maker fee; δ_E is the difference in slope between
charged and never-charged series while the charged ones are not being charged. Brackets are 95% intervals. Last trades,
repaired series.

## Result

**The clean-controls fit is not a difference-in-differences.** It drops every price a charged series has while it is not
charged, and the baseline with it. What it returns is δ_E + δ, near enough: the slope of charged series minus the slope of
never-charged ones in the same months.

**With the baseline kept, the interval includes zero on all four clocks.** The rule of Addendum 10 for claiming an effect is
not met. The design does not show whether the fee changed the slope.

| Clock | δ, difference-in-differences | SE | δ_E (SE) | Within-month contrast |
|---|---|---|---|---|
""" + "".join(
        f"| {NAMES[c]} | **{iv(fits[c])}** | {fits[c]['delta_did_se']:.4f} | "
        f"{num(fits[c]['delta_ever'], '+.4f')} ({fits[c]['delta_ever_se']:.4f}) | {iv(contrast[c])} |\n" for c in CLOCKS) + f"""
- **The precise zero was two numbers that cancel.** On all prices δ_E is {num(all_['delta_ever'], '+.4f')} and δ is {num(all_['delta_did'], '+.4f')}. Neither is
  distinguishable from zero on its own.
- **The one contrast that excluded zero was mostly baseline.** On S1 the contrast is {num(contrast['s1']['delta_did'], '+.4f')}. Of that, δ_E is {num(s1['delta_ever'], '+.4f')} and δ is
  {num(s1['delta_did'], '+.4f')}. So by the point estimates rule 4 of Addendum 9 failed on a gap between the two groups of series more than on the
  fee. Here too neither part is distinguishable from zero on its own.
- **The intervals are wide.** Half-widths run from {1.96 * all_['delta_did_se']:.3f} to {1.96 * fits['open_24h']['delta_did_se']:.3f}, against a slope of +0.025 on the standard sample before
  May 2025. All four intervals include a rise of that size. Those at 24h after open and on S1 also include a fall of that size.

| Clock | Charged prices | Never charged | Baseline | Charged series | Events |
|---|---|---|---|---|---|
""" + "".join(
        f"| {NAMES[c]} | {fits[c]['n_treated_obs']:,} | {base[c]['never_charged_prices']:,} | {base[c]['baseline_prices']:,} | "
        f"{fits[c]['n_treated_series']} | {fits[c]['n_clusters']:,} |\n" for c in CLOCKS) + f"""
Every fit has {fits['all_prices']['months']} calendar months except S1, which has {s1['months']}. The control rows of the regression are the never-charged and
the baseline prices together.

## Is the charged group the same before and after?

**Partly.** On all prices {b['series_with_prices_before']} of the {b['charged_series']} charged series have any price before their first charge. Those {b['series_with_prices_before']} supply {b['share_from_those_series']:.0%} of the
charged prices, so the other {none} matter little by weight. But the {b['series_with_prices_before']} do not weigh the same on the two sides: the distribution
of baseline prices over series and that of charged prices overlap by {overlap(b):.0%}.

| Clock | Charged series | With prices before the first charge | Their share of charged prices | Overlap of the two distributions |
|---|---|---|---|---|
""" + "".join(
        f"| {NAMES[c]} | {base[c]['charged_series']} | {base[c]['series_with_prices_before']} | {base[c]['share_from_those_series']:.1%} | {overlap(base[c]):.0%} |\n"
        for c in CLOCKS) + """
The overlap is 100% if every series has the same share of the baseline as of the charged prices and 0% if no series has both.
It was added to Addendum 10's two numbers after they were computed; it describes and carries no rule.

The largest series on each side, all prices:

| Series | Baseline prices | Share of baseline | Charged prices | Share of charged |
|---|---|---|---|---|
""" + "".join(
        f"| {s['series_ticker']} | {s['before']:,} | {s['before'] / b['baseline_prices']:.1%} | {s['charged']:,} | {s['charged'] / b['charged_prices']:.1%} |\n"
        for s in shown) + f"""
Four series on economic releases (KXCPI, KXCPIYOY, KXU3, KXPAYROLLS) are {releases('before', 'baseline_prices'):.0%} of the baseline and {releases('charged', 'charged_prices'):.0%} of the charged
prices. One δ_E stands for all of them, so this change of mix among the charged series is inside δ. All baseline prices come from
before the first charge: no series in the panel has prices after leaving the list.

## What the printed lists reached

The paper quotes these shares and no result file held them. Markets that pass the volume and duration filters, by closing date.

| Closed | Lists in force | Markets | Charged, share of markets | Share of volume |
|---|---|---|---|---|
| 13 May – 4 June 2025 | 29 series | {lists['first_list_alone']['markets']:,} | {lists['first_list_alone']['share_of_markets']:.1%} | {lists['first_list_alone']['share_of_volume']:.1%} |
| 13 May – 7 July 2025 | 29, then 39 | {lists['first_two_lists']['markets']:,} | {lists['first_two_lists']['share_of_markets']:.1%} | {lists['first_two_lists']['share_of_volume']:.1%} |
| 13 May – 17 September 2025 | 29, 39, 48, 101, 111 | {lists['through_17_sep']['markets']:,} | {lists['through_17_sep']['share_of_markets']:.1%} | {lists['through_17_sep']['share_of_volume']:.1%} |

The 8.0% and 61% that Addendum 2 calls the "first list era" cover the first **two** lists. Under the first alone the share of volume
is {lists['first_list_alone']['share_of_volume']:.1%}. For 17 September itself the schedule used here holds the {m['series_after_last_list']} series of its lower bound, not
the 111 printed that day (`docs/known_gaps.md`).

## Checks

- The all-prices fit returns the second pass's value: largest difference {m['all_prices_reproduces_second_pass']:.0e}.
- `tests/test_r2_did.py` plants a permanent difference and no fee effect. The full regression finds zero; the clean-controls fit
  returns the permanent difference.
- Reproduce: `python tools/run_fee_baseline.py`, after `run_second_pass.py` and `run_third_pass.py`.
"""


def merge() -> dict:
    lists = json.loads((WORK / "printed_lists.json").read_text(encoding="utf-8"))
    parts = {c: json.loads((WORK / f"{c}.json").read_text(encoding="utf-8")) for c in CLOCKS}
    finished = max((WORK / f"{c}.json").stat().st_mtime for c in CLOCKS)
    known, t3 = second.stored("second_pass.json"), second.stored("third_pass.json")
    contrast = {"all_prices": known["did_repaired"]["clean_controls"], "no_day_0": known["did_no_day0"],
                "open_24h": known["did_open_24h"], "s1": t3["did_s1"]}
    signs = {1 if parts[c]["delta_did"] > 0 else -1 for c in CLOCKS
             if parts[c]["delta_did_ci_lo"] > 0 or parts[c]["delta_did_ci_hi"] < 0}
    excluding = [c for c in CLOCKS if parts[c]["delta_did_ci_lo"] > 0 or parts[c]["delta_did_ci_hi"] < 0]
    return {
        "specification": "docs/analysis_plan.md Addendum 10",
        "status": "correction of a mislabeled estimator; specification pushed (125eefb) before the three new fits",
        "computed_ts": datetime.fromtimestamp(finished, UTC).isoformat(timespec="seconds"),
        "all_prices_reproduces_second_pass": second.gap(parts["all_prices"], known["did_repaired"]["twfe"]),
        "rule": {"effect_may_be_claimed": len(excluding) == len(CLOCKS) and len(signs) == 1,
                 "clocks_excluding_zero": excluding},
        "difference_in_differences": parts,
        "within_month_contrast": {c: {k: v[k] for k in ("delta_did", "delta_did_se", "delta_did_ci_lo",
                                                       "delta_did_ci_hi", "n_treated_obs", "n_control_obs",
                                                       "n_treated_series")} for c, v in contrast.items()},
        "printed_lists": lists,
        "series_after_last_list": len(load_fee_schedule()["scope_bounds_post_pdf"]["lower"]),
    }


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    if "--part" in sys.argv:
        run_part(sys.argv[sys.argv.index("--part") + 1])
    else:
        if "--report" not in sys.argv:
            run_all()
        merged = merge()
        (REPORTS / "fee_baseline.json").write_text(
            json.dumps(merged, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
        (REPORTS / "fee_baseline.md").write_text(render(merged), encoding="utf-8", newline="\n")
        print("written reports/r2/fee_baseline.json and .md")
