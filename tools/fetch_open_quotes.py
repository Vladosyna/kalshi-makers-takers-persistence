"""Bid and ask 24 hours after open, for a sample of contracts (Addendum 9, B2).

5,000 contracts per period, drawn from those that have a last trade 24 hours after
open (the B1 sample of Addendum 8), allocated to categories in proportion by largest
remainder, seed 20261226. One request per contract to the public
`/historical/markets/{ticker}/candlesticks`, hourly candles from the open to
open + 24h, at no more than RATE requests a second.

The quote kept is the last candle carrying both a bid and an ask. Kalshi writes a
missing bid as 0 and a missing ask as 1; both are stored as they come, and the
analysis decides what to do with them.

Every answer is appended to a JSONL file and skipped on restart. Outputs, all
gitignored (Kalshi's data, regenerable): data/third_pass/quote_sample.parquet and
open_quotes.parquet.

Usage:
    python tools/fetch_open_quotes.py --sample   # only draw the sample
    python tools/fetch_open_quotes.py
"""

from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import polars as pl

import run_second_pass as second
from kalshi_mt.api.http import TokenBucket
from kalshi_mt.api.kalshi import KalshiClient
from kalshi_mt.r2.decomposition_v2 import SEED, UNMAPPED
from kalshi_mt.util import PROJECT_ROOT, load_config

WORK = PROJECT_ROOT / "data" / "third_pass"
SAMPLE, PARTIAL, OUT = WORK / "quote_sample.parquet", WORK / "open_quotes.partial.jsonl", WORK / "open_quotes.parquet"
PER_PERIOD, RATE, IN_FLIGHT = 5_000, 4.5, 6


def allocate(sizes: dict[str, int], total: int) -> dict[str, int]:
    """Largest-remainder shares of `total`, proportional to `sizes`."""
    whole = sum(sizes.values())
    exact = {k: total * v / whole for k, v in sizes.items()}
    out = {k: int(x) for k, x in exact.items()}
    for k in sorted(exact, key=lambda k: (out[k] - exact[k], k))[: total - sum(out.values())]:
        out[k] += 1
    return out


def draw() -> pl.DataFrame:
    _, repaired = second.panels()
    frame = second.clock_panel("open_24h", repaired).with_columns(
        pl.col("category").fill_null(UNMAPPED).alias("stratum"), second.IS_PRE.alias("pre"))
    parts = []
    for pre in (True, False):
        period = frame.filter(pl.col("pre") == pre)
        sizes = dict(period.group_by("stratum").len().sort("stratum").iter_rows())
        for stratum, n in allocate(sizes, PER_PERIOD).items():
            parts.append(period.filter(pl.col("stratum") == stratum).sort("ticker").sample(n, seed=SEED))
    opened = pl.read_parquet(second.CONTRACTS).select("ticker", "open_epoch")
    sample = pl.concat(parts).select("ticker", "stratum", "pre").join(opened, on="ticker").sort("ticker")
    WORK.mkdir(parents=True, exist_ok=True)
    sample.write_parquet(SAMPLE)
    return sample


async def fetch(rows: list[dict], sink) -> None:
    gate, done, t0 = asyncio.Semaphore(IN_FLIGHT), 0, time.time()
    client = KalshiClient(TokenBucket(RATE, 1), base_url=load_config()["kalshi"]["base_url"])

    async def one(r: dict) -> None:
        nonlocal done
        clock = r["open_epoch"] + 24 * second.HOUR
        async with gate:
            candles = await client.get_historical_candlesticks(r["ticker"], r["open_epoch"], clock, 60)
        quoted = [c for c in candles if c.has_quote and c.end_period_ts and c.end_period_ts <= clock]
        last = max(quoted, key=lambda c: c.end_period_ts, default=None)
        sink.write(json.dumps({
            "ticker": r["ticker"], "candles": len(candles), "clock": clock,
            "quote_epoch": last.end_period_ts if last else None,
            "bid": last.yes_bid.close_dollars if last else None,
            "ask": last.yes_ask.close_dollars if last else None}) + "\n")
        done += 1
        if done % 500 == 0 or done == len(rows):
            sink.flush()
            print(f"  {done:,}/{len(rows):,} contracts, {time.time() - t0:.0f}s", flush=True)

    try:
        await asyncio.gather(*(one(r) for r in rows))
    finally:
        await client.aclose()


def main() -> int:
    sample = pl.read_parquet(SAMPLE) if SAMPLE.exists() else draw()
    print(sample.group_by("pre", "stratum").len().sort("pre", "len", descending=True).rows())
    if "--sample" in sys.argv:
        return 0
    have = set()
    if PARTIAL.exists():
        with open(PARTIAL, encoding="utf-8") as f:
            have = {json.loads(line)["ticker"] for line in f if line.endswith("\n")}
    rows = [r for r in sample.iter_rows(named=True) if r["ticker"] not in have]
    print(f"{len(rows):,} contracts to ask about")
    if rows:
        with open(PARTIAL, "a", encoding="utf-8") as sink:
            asyncio.run(fetch(rows, sink))
    quotes = pl.read_ndjson(PARTIAL, infer_schema_length=None).unique(subset=["ticker"], keep="first").sort("ticker")
    quotes.write_parquet(OUT)
    print(f"{len(quotes):,} written, {quotes['bid'].count():,} with a quote")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
