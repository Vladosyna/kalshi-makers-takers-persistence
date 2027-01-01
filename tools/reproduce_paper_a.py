"""Recompute the results of Paper A from prices, and compare them with the stored files.

    python tools/reproduce_paper_a.py              # every part, one after another where memory asks for it
    python tools/reproduce_paper_a.py --part b1    # one part
    python tools/reproduce_paper_a.py --list

Starts from the files in PRICES: one row per contract and moment, already read off the
trade tape. They are Kalshi's data and not handed out. How to collect them is in the
README of the reviewers' archive (in the repository: tools/review_archive_readme.md).
Without them this stops and names the missing ones.
Nothing is fetched and nothing is written. Each part calls the function
that produced the stored result and prints the largest absolute difference between the
two, over every number in it. The bootstraps are seeded, so the difference should be
rounding error.

What this cannot recompute, because it needs the tape (12 GB) or the market database
(15 GB): the prices themselves, the returns of makers and takers, the other counts
in reports/r1/sample_checks.json, and the share of markets that the first fee lists
reached. Both can be collected again from Kalshi's public interface (`kmt fetch`).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import polars as pl

import measure_r1_sample as sample
import run_decomposition_v2 as v2
import run_fee_baseline as fee
import run_second_pass as second
import run_third_pass as third
from kalshi_mt.r1.regression import fit_mz_regression
from kalshi_mt.util import PROJECT_ROOT

PRICES = [v2.PANEL, v2.PANEL_24H, v2.CATALOG, second.TIMING, second.CONTRACTS, second.PRICES, third.CONTRACTS, third.PRICES, third.QUOTES]
TOLERANCE = 1e-6  # far below the last digit the paper prints


def by_year() -> dict:
    """The slope by calendar year of the earlier period (Section 3)."""
    pre, _ = v2.windows(pl.read_parquet(v2.PANEL))
    fits = {str(y): fit_mz_regression(pre.filter(pl.from_epoch("close_time_epoch").dt.year() == y)) for y in range(2021, 2026)}
    return {y: {"fit": {"n": f.n, "psi": f.psi, "psi_se": f.psi_se}} for y, f in fits.items()}


def fee_clock(name: str) -> dict:
    panel, schedule = fee.panel(name), fee.load_fee_schedule()
    return {**second.clean(fee.asdict(fee.fit_did(panel, schedule))), "baseline": fee.baseline(panel, schedule)}


def r2(name: str) -> dict:
    return json.loads((PROJECT_ROOT / "reports" / "r2" / f"{name}.json").read_text(encoding="utf-8"))


def r1_slopes() -> dict:
    report = json.loads((PROJECT_ROOT / "reports" / "r1" / "r1_report.json").read_text(encoding="utf-8"))
    return {y: {"fit": {k: x["fit"][k] for k in ("n", "psi", "psi_se")}} for y, x in report["by_year_psi"].items()}


# Parts in one line run side by side. The large regressions hold a design matrix of
# 1.3 million rows each, several gigabytes with its copies, and run alone.
STAGES = [
    ["by_year", "grid", "b1", "same_contracts", "day0", "categories", "metadata"],
    ["field_check", "coverage", "scheduled", "decomposition"], ["two_sided", "quotes", "sports"],
    ["lock_checks"], ["publication", "did_open_24h"], ["did_repaired"], ["event_repaired"], ["event_contrast"],
    ["did_no_day0"], ["did_s1", "fee_open_24h", "fee_s1"], ["fee_all_prices"], ["fee_no_day_0"],
]
SECOND = ("b1", "same_contracts", "day0", "categories", "metadata", "lock_checks", "did_repaired", "event_repaired", "did_no_day0", "did_open_24h")
TIMES = ("computed_ts", "part_computed_ts")


def run_part(name: str) -> float:
    if name == "by_year":
        new, old = by_year(), r1_slopes()
    elif name == "grid":
        new, old = sample.grid(), json.loads(sample.OUT.read_text(encoding="utf-8"))["grid"]
    elif name == "decomposition":
        new, old = json.loads(json.dumps(v2.run())), r2("decomposition_v2")
    elif name.startswith("fee_"):
        new, old = fee_clock(name[4:]), r2("fee_baseline")["difference_in_differences"][name[4:]]
    elif name in SECOND:
        new, old = second.PARTS[name](), r2("second_pass")[name]
    else:
        new, old = third.PARTS[name](), r2("third_pass")[name]
    return second.gap(json.loads(json.dumps(new)), {k: v for k, v in old.items() if k not in TIMES})


def main() -> int:
    if "--list" in sys.argv:
        print("\n".join(p for stage in STAGES for p in stage))
        return 0
    missing = [p.relative_to(PROJECT_ROOT).as_posix() for p in PRICES if not p.exists()]
    if missing:
        print("This recomputes the results from prices, and these files are not here:\n  " + "\n  ".join(missing)
              + "\nThe section \"Collect the prices\" of the reviewers' README says how to make them.")
        return 2
    if "--part" in sys.argv:
        name, t0 = sys.argv[sys.argv.index("--part") + 1], time.time()
        gap = run_part(name)
        print(f"{'same' if gap <= TOLERANCE else 'DIFFERS'}  {name:16} largest difference {gap:.1e}, {time.time() - t0:.0f}s", flush=True)
        return int(gap > TOLERANCE)
    env, failed, start = {**os.environ, "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4", "PYTHONIOENCODING": "utf-8"}, 0, datetime.now(UTC)
    for stage in STAGES:
        running = [subprocess.Popen([sys.executable, __file__, "--part", p], env=env) for p in stage]
        failed += sum(r.wait() != 0 for r in running)
    print(f"{sum(map(len, STAGES)) - failed} of {sum(map(len, STAGES))} parts give the stored result, {(datetime.now(UTC) - start).seconds // 60 + 1} minutes")
    return int(failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
