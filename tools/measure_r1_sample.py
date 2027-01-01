"""Sizes of the sample against the original's: filters, tape, lookback days, price grid.

Four things the papers state about counts and no result file held:

1. FUNNEL. What each filter removes from the earlier period.
2. TAPE. How many trades the tape holds, and how many of them belong to the
   424,646 contracts of the sample. The tape is the larger set: it was collected
   for every contract that had passed the filters at collection time.
3. LOOKBACK. How many contracts have a price on each of the eleven days, under
   three rules for a day without a trade, against Tables 1 and 5 of Bürgi, Deng
   and Whelan (January 2026). An average of 3.39 prices per contract does not
   settle which rule they used. The gaps do: a contract that reaches back to day
   k but has no price on an earlier one is rare in their tables and common under
   any rule that skips empty days.
4. GRID. How many prices lie below 1 cent or above 99. None before May 2025; later
   some markets trade in steps of a tenth of a cent.

Counts only. No slope is estimated here. Reads the database and the tape
read-only, and only the months up to April 2025. Takes a few seconds.

    python tools/measure_r1_sample.py             # writes reports/r1/sample_checks.json
    python tools/measure_r1_sample.py --pdf X.pdf # also checks the typed tables against the original
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys

import duckdb
import polars as pl

from kalshi_mt.r1.reconcile import BDW_TARGETS
from kalshi_mt.util import PROJECT_ROOT, load_config

OUT = PROJECT_ROOT / "reports" / "r1" / "sample_checks.json"
PANEL = PROJECT_ROOT / "data" / "pooled_panel.parquet"
PRE_END = 1746057600  # 2025-05-01T00:00Z, the boundary used everywhere else

# Bürgi, Deng and Whelan, January 2026, Table 5: days before the close, slope,
# its standard error, observations. Typed from the PDF; --pdf checks them.
TABLE_5 = [(0, 0.036, 0.001, 46_282), (1, 0.017, 0.006, 26_835), (2, 0.041, 0.007, 13_996), (3, 0.036, 0.008, 12_281),
           (4, 0.032, 0.008, 11_201), (5, 0.029, 0.009, 9_918), (6, 0.021, 0.009, 8_631), (7, 0.037, 0.010, 7_178),
           (8, 0.035, 0.010, 7_024), (9, 0.040, 0.010, 6_886), (10, 0.038, 0.010, 6_754)]
# Table 1: contracts by the furthest day with a price.
TABLE_1 = [19_338, 12_861, 1_723, 1_083, 1_311, 1_288, 1_461, 159, 150, 154, 6_754]


def funnel(conn: sqlite3.Connection) -> dict:
    rows = conn.execute("SELECT ticker, open_time_epoch, close_time_epoch, event_ticker FROM markets "
                        "WHERE in_r1_window = 1 AND volume_fp >= 1000").fetchall()
    day = [t for t, a, b, _ in rows if a is not None and b is not None and b - a >= 86400]
    n = {"no_quotes_served": 0, "spread_over_20c": 0, "not_fetched": 0, "passed": 0}
    for t in day:
        q = conn.execute("SELECT spread FROM quotes WHERE ticker = ?", (t,)).fetchone()
        n["not_fetched" if q is None else "no_quotes_served" if q[0] is None else "spread_over_20c" if q[0] > 0.2 + 1e-9 else "passed"] += 1
    return {"volume": len(rows), "events_at_volume": len({r[3] for r in rows}), "under_24h": len(rows) - len(day), "volume_and_24h": len(day), **n}


def tape(conn: sqlite3.Connection, sample: set[str]) -> dict:
    counts = dict(conn.execute("SELECT ticker, trade_count FROM pass2_progress"))
    return {"contracts": len(counts), "trades": sum(counts.values()),
            "sample_contracts": len(sample), "sample_trades": sum(counts.get(t, 0) for t in sample)}


def profile(have: dict[int, int], reach: list[int]) -> dict:
    """Share of contracts with a price on each day, and the share with a gap there."""
    n = have[0]
    return {"prices_per_contract": sum(have.values()) / n, "share_by_day": [have[k] / n for k in range(11)],
            "gap_share_by_day": [1 - have[k] / reach[k] for k in range(11)]}


def lookback(pre: pl.DataFrame) -> dict:
    base = PROJECT_ROOT / load_config()["storage"]["parquet_dir"]
    files = [f.as_posix() for f in base.glob("month=*/*.parquet") if f.parent.name[6:] <= "2025-04"]
    con = duckdb.connect()
    con.execute("SET memory_limit='3GB'; SET threads=4; SET timezone='America/New_York'")
    con.register("m", pre.to_arrow())
    con.execute(f"""CREATE TABLE tr AS SELECT ticker, created_time::TIMESTAMPTZ::TIMESTAMP AS ts, to_timestamp(close_time_epoch)::TIMESTAMP AS ct
                    FROM read_parquet({files}, union_by_name=true) JOIN m USING (ticker)
                    WHERE epoch(created_time::TIMESTAMPTZ) <= close_time_epoch""")
    con.execute("CREATE TABLE d0 AS SELECT ticker, max(ts) AS t0, any_value(ct) AS ct FROM tr GROUP BY 1")
    con.execute("""CREATE TABLE later AS SELECT d0.ticker, d.d, d0.t0 - d.d * INTERVAL 1 DAY AS rf, max(tr.ts) AS c
                   FROM d0 CROSS JOIN range(1, 11) d(d) JOIN tr ON tr.ticker = d0.ticker AND tr.ts <= d0.t0 - d.d * INTERVAL 1 DAY GROUP BY ALL""")
    n = con.execute("SELECT count(*) FROM d0").fetchone()[0]
    out = {}
    for name, rule in (("carry_forward", "true"), ("skip_if_no_trade_that_et_day", "c::DATE = rf::DATE"),
                       ("skip_if_no_trade_in_24h", "c > rf - INTERVAL 1 DAY")):
        have = {0: n, **dict(con.execute(f"SELECT d, count(*) FROM later WHERE {rule} GROUP BY 1").fetchall())}
        far = con.execute(f"SELECT k, count(*) FROM (SELECT max(d) AS k FROM later WHERE {rule} GROUP BY ticker) GROUP BY 1").fetchall()
        out[name] = profile(have, [n] + [sum(c for k, c in far if k >= day) for day in range(1, 11)])
    # The rule this project first used: as the second one, and a contract whose
    # final trade is not on the closing day gives no price at all.
    kept, rows = con.execute("""WITH s AS (SELECT ticker FROM d0 WHERE t0::DATE = ct::DATE)
        SELECT (SELECT count(*) FROM s), (SELECT count(*) FROM later JOIN s USING (ticker) WHERE c::DATE = rf::DATE)""").fetchone()
    out["first_rule_of_this_project"] = {"contracts": kept, "share_dropped": 1 - kept / n, "prices_per_contract": 1 + rows / kept}
    return out


def grid() -> dict:
    p = pl.read_parquet(PANEL, columns=["p", "lookback_day", "close_time_epoch"])
    beyond = (pl.col("p") < 0.01 - 1e-9) | (pl.col("p") > 0.99 + 1e-9)
    earlier = pl.col("close_time_epoch") < PRE_END
    return {name: p.filter(cut).select(pl.len().alias("prices"), beyond.sum().alias("beyond_1_and_99_cents"),
                                       (pl.col("lookback_day") == 0).sum().alias("final_trades"),
                                       (beyond & (pl.col("lookback_day") == 0)).sum().alias("final_trades_beyond")).to_dicts()[0]
            for name, cut in (("earlier_period", earlier), ("later_period", ~earlier))}


def original() -> dict:
    have = {d: n for d, _, _, n in TABLE_5}
    assert sum(have.values()) == BDW_TARGETS["yes_prices"] and sum(TABLE_1) == have[0] == BDW_TARGETS["yes_contracts"]
    return {"source": "Bürgi, Deng and Whelan, January 2026, Tables 1 and 5",
            "table_5": [{"day": d, "psi": p, "se": s, "observations": n} for d, p, s, n in TABLE_5],
            "table_1": TABLE_1, **profile(have, [sum(TABLE_1[k:]) for k in range(11)])}


def check_pdf(path: str) -> None:
    from pypdf import PdfReader
    text = re.sub(r"\s+", " ", " ".join(p.extract_text() for p in PdfReader(path).pages))
    for day, psi, se, n in TABLE_5:
        if not re.search(rf"\b{day} Day {psi:.3f}\*+ \({se:.3f}\) -\d\.\d+\*+ \(\d\.\d+\) {n:,}", text):
            raise SystemExit(f"Table 5, day {day}: not in the PDF as typed")
    for k, n in enumerate(TABLE_1):
        label = ("Closing day only", "Closing day and day before closing")[k] if k < 2 else f"Closing day and {k} days before closing"
        if f"{label} {n:,}" not in text:
            raise SystemExit(f"Table 1, {label!r}: {n:,} is not in the PDF")
    if "-9.64% while for Takers it was -31.46%" not in text:
        raise SystemExit("maker and taker returns are not in the PDF as recorded")
    print("Tables 1 and 5 and the maker and taker returns match the PDF")


if __name__ == "__main__":
    if "--pdf" in sys.argv:
        check_pdf(sys.argv[sys.argv.index("--pdf") + 1])
    panel = pl.scan_parquet(PANEL).select("ticker", "close_time_epoch").unique().collect()
    conn = sqlite3.connect(f"file:{(PROJECT_ROOT / load_config()['storage']['db_path']).as_posix()}?mode=ro", uri=True)
    result = {"computed_by": "tools/measure_r1_sample.py", "funnel_earlier_period": funnel(conn),
              "tape": tape(conn, set(panel["ticker"])), "original": original(),
              "lookback_earlier_period": lookback(panel.filter(pl.col("close_time_epoch") < PRE_END)), "grid": grid()}
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"written {OUT.relative_to(PROJECT_ROOT)}")
