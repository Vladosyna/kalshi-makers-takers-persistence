"""Last trade at or before several instants per ticker, in two scans of the tape.

Same answer as TradeStore.last_trade_at_or_before, different plan. That method
takes any number of refs per ticker through an ASOF join and has to rescan the
whole tape for every ticker batch: 170 scans for 424,646 contracts. When each
ticker needs only a few instants, no ASOF join is needed. The first scan finds the
last instant at or before each ref, the second reads the price at that instant.
Both are hash aggregates, run month by month, so memory stays bounded.

A ref can also ask for the last trade with a YES taker or with a NO taker only
(Addendum 9, B1): a YES taker buys at the ask, a NO taker at the bid.

The tie-break is the panel's own (store/parquet.py): smallest trade_id within the
instant.
"""

from __future__ import annotations

import polars as pl

from kalshi_mt.store.parquet import TradeStore

# Leaves room for the rest of the machine; the queries spill.
MEMORY_GB, THREADS = 6, 8
SIDES = ("yes", "no")

_TAPE = """(SELECT ticker, trade_id, yes_price_dollars AS price, taker_outcome_side AS side,
                  CAST(epoch(CAST(created_time AS TIMESTAMPTZ)) AS BIGINT) AS e
           FROM read_parquet(?)
           WHERE yes_price_dollars IS NOT NULL AND created_time IS NOT NULL)"""


def last_trades(store: TradeStore, refs: pl.DataFrame, sides: dict[str, str] | None = None) -> pl.DataFrame:
    """`refs`: one row per ticker, every other column an instant (epoch seconds,
    null = not wanted). Returns (ticker, ref, price, trade_epoch), `ref` being the
    column name; a ref with no earlier trade has no row. `sides` maps a ref to
    'yes' or 'no', the taker side its trade must have; other refs take any trade.
    Prices are YES prices whatever the side."""
    names, sides = [c for c in refs.columns if c != "ticker"], sides or {}
    if refs["ticker"].n_unique() != len(refs):
        raise ValueError("last_trades wants one row per ticker")
    if not set(sides) <= set(names) or not set(sides.values()) <= set(SIDES):
        raise ValueError(f"sides must map refs to one of {SIDES}")
    con = store._aggregate_connection()
    con.execute(f"SET memory_limit = '{MEMORY_GB}GB'")
    con.execute(f"SET threads = {THREADS}")
    con.register("refs_df", refs.to_arrow())
    con.execute("CREATE TEMP TABLE refs AS SELECT * FROM refs_df")
    def on_side(n: str) -> str:
        return f" AND t.side = '{sides[n]}'" if n in sides else ""
    maxima = ", ".join(f'max(t.e) FILTER (WHERE t.e <= r."{n}"{on_side(n)}) AS "{n}"' for n in names)
    latest = "greatest(" + ", ".join(f'r."{n}"' for n in names) + ")"
    # The price at an instant, over all its trades and over each side's trades.
    at_instant = "arg_min(t.price, t.trade_id) AS \"any\", " + ", ".join(
        f"arg_min(t.price, t.trade_id) FILTER (WHERE t.side = '{s}') AS \"{s}\"" for s in SIDES)
    paths = [str(store.base / f"month={m}" / "*.parquet") for m in store.months_on_disk()]
    try:
        hits = pl.concat([
            con.execute(f"SELECT t.ticker, {maxima} FROM {_TAPE} t JOIN refs r ON t.ticker = r.ticker "
                        f"AND t.e <= {latest} GROUP BY t.ticker", [path]).pl()
            for path in paths
        ]).group_by("ticker").agg(pl.col(n).max() for n in names)
        wanted = (hits.unpivot(index="ticker", on=names, variable_name="ref", value_name="e").drop_nulls("e")
                  .with_columns(pl.col("ref").replace_strict(sides, default="any", return_dtype=pl.String).alias("side")))
        con.register("wanted_df", wanted.to_arrow())
        # One row per instant: two refs often resolve to the same trade.
        con.execute("CREATE TEMP TABLE wanted AS SELECT DISTINCT ticker, e FROM wanted_df")
        prices = pl.concat([
            con.execute(f"SELECT t.ticker, t.e, {at_instant} FROM {_TAPE} t "
                        "JOIN wanted w ON t.ticker = w.ticker AND t.e = w.e GROUP BY t.ticker, t.e",
                        [path]).pl()
            for path in paths
        ]).unpivot(index=["ticker", "e"], on=["any", *SIDES], variable_name="side", value_name="price").drop_nulls("price")
    finally:
        con.close()
    return (wanted.join(prices, on=["ticker", "e", "side"], how="inner")
            .select("ticker", "ref", "price", pl.col("e").alias("trade_epoch")).sort("ticker", "ref"))
