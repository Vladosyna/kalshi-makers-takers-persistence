"""Fetch early-close metadata for every in-scope contract (Addendum 8, B2).

    can_close_early, early_close_condition, expected_expiration_time,
    latest_expiration_time, occurrence_datetime

The collector never stored these. They come from the same public, unauthenticated
endpoints as everything else: `/historical/markets?tickers=a,b,c` answers up to
BATCH contracts per request, so 424,646 contracts take a few thousand requests.
Whatever that endpoint does not know is asked of the live `/markets`.

At most RATE requests a second, backing off on 429 and 5xx. Every answered batch is
appended to a JSONL file and skipped on restart. Output: data/market_timing.parquet
(gitignored: it is Kalshi's data, and regenerable).

Usage:
    python tools/fetch_market_timing.py
"""

from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import httpx
import polars as pl

from kalshi_mt.util import PROJECT_ROOT, load_config

PANEL = PROJECT_ROOT / "data" / "pooled_panel.parquet"
PARTIAL = PROJECT_ROOT / "data" / "market_timing.partial.jsonl"
OUT = PROJECT_ROOT / "data" / "market_timing.parquet"
BATCH, RATE, IN_FLIGHT = 150, 4.5, 14
FIELDS = ("open_time", "close_time", "can_close_early", "early_close_condition",
          "expected_expiration_time", "latest_expiration_time", "occurrence_datetime",
          "settlement_ts", "result")


class Pacer:
    def __init__(self, rate: float) -> None:
        self.gap, self.next, self.lock = 1.0 / rate, 0.0, asyncio.Lock()

    async def wait(self) -> None:
        async with self.lock:
            now = time.monotonic()
            self.next = max(self.next, now) + self.gap
            delay = self.next - self.gap - now
        if delay > 0:
            await asyncio.sleep(delay)


async def ask(client: httpx.AsyncClient, pacer: Pacer, path: str, tickers: list[str]) -> list[dict]:
    for attempt in range(8):
        await pacer.wait()
        try:
            r = await client.get(path, params={"tickers": ",".join(tickers), "limit": 1000})
        except httpx.TransportError:
            await asyncio.sleep(2 ** attempt)
            continue
        if r.status_code == 200:
            return r.json().get("markets") or []
        if r.status_code != 429 and r.status_code < 500:
            raise SystemExit(f"{path} answered {r.status_code}: {r.text[:200]}")
        await asyncio.sleep(2 ** attempt)
    raise SystemExit(f"{path} kept failing; rerun to resume")


async def fetch(path: str, tickers: list[str], sink) -> None:
    base = load_config()["kalshi"]["base_url"]
    batches = [tickers[i:i + BATCH] for i in range(0, len(tickers), BATCH)]
    pacer, gate, done, t0 = Pacer(RATE), asyncio.Semaphore(IN_FLIGHT), 0, time.time()
    async with httpx.AsyncClient(base_url=base, timeout=60) as client:
        async def one(batch: list[str]) -> None:
            nonlocal done
            async with gate:
                for m in await ask(client, pacer, path, batch):
                    sink.write(json.dumps({"ticker": m["ticker"], "from": path,
                                           **{f: m.get(f) for f in FIELDS}}) + "\n")
            done += 1
            if done % 200 == 0 or done == len(batches):
                sink.flush()
                print(f"  {path}: {done:,}/{len(batches):,} requests, {time.time() - t0:.0f}s", flush=True)
        await asyncio.gather(*(one(b) for b in batches))


def have() -> set[str]:
    if not PARTIAL.exists():
        return set()
    with open(PARTIAL, encoding="utf-8") as f:
        return {json.loads(line)["ticker"] for line in f if line.endswith("\n")}


def main() -> int:
    wanted = sorted(pl.read_parquet(PANEL, columns=["ticker"])["ticker"].unique().to_list())
    for path in ("/historical/markets", "/markets"):
        missing = sorted(set(wanted) - have())
        print(f"{path}: {len(missing):,} contracts to ask about")
        if missing:
            with open(PARTIAL, "a", encoding="utf-8") as sink:
                asyncio.run(fetch(path, missing, sink))
    frame = (pl.read_ndjson(PARTIAL, infer_schema_length=None).unique(subset=["ticker"], keep="first")
             .filter(pl.col("ticker").is_in(wanted)).sort("ticker"))
    frame.write_parquet(OUT)
    print(f"{len(frame):,} of {len(wanted):,} contracts written to {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
