"""The maker >=50c margin (r2/maker_margin.py) and its fee ribbon in one pass.

compute_maker_margin_ge_50c walks every fill in Python: about 1.6 hours over the R2
tape, and the ribbon repeats it 11 times. Here DuckDB computes the same expressions, in
the same order, and only ever holds two rows of running sums (maker and taker), so memory
does not depend on the tape. Grouping fills by price and size first looked cheaper and ran
out of memory on the real tape.

The fee RULES are not restated in SQL. fees/schedule.py's `entry_for` is asked once
per (series, index-market flag, schedule date) which entry governs, and only its
(form, rate) reaches the query, so the two implementations cannot disagree about who
pays what. tests/test_maker_margin_sql.py pins the arithmetic against the original.

Several series columns can be priced at once, which is how repaired and unrepaired
series are compared on identical fills.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import duckdb
import polars as pl

from kalshi_mt.fees.returns import COUNTERFACTUAL_AS_OF
from kalshi_mt.fees.schedule import entry_for

_FEE = """CREATE MACRO fee(form, rate, c, p) AS CASE
    WHEN form = 'none' OR rate = 0 THEN 0::DOUBLE
    WHEN form = 'flat_per_contract' THEN ceil(rate * c * 100::DOUBLE - 1e-9::DOUBLE) / 100::DOUBLE
    ELSE ceil(rate * c * p * (1::DOUBLE - p) * 100::DOUBLE - 1e-9::DOUBLE) / 100::DOUBLE END"""

# Deduplicating by grouping every fill on its trade_id is what makes the original
# scan slow. Repeats are a handful, so find them first, on a 64-bit hash, and group
# only those. A hash collision costs nothing: the group key is still the trade_id.
_REPEATED = """CREATE OR REPLACE TEMP TABLE repeated AS
    SELECT hash(trade_id) AS h FROM read_parquet(?)
    WHERE ticker IN (SELECT ticker FROM mk) GROUP BY h HAVING count(*) > 1"""
_COLUMNS = ("ticker", "count_fp", "yes_price_dollars", "taker_outcome_side", "created_time")
_UNIQUE_FILLS = f"""(
    SELECT {', '.join(_COLUMNS)} FROM read_parquet(?)
    WHERE hash(trade_id) NOT IN (SELECT h FROM repeated)
    UNION ALL
    SELECT {', '.join(f'any_value({c}) AS {c}' for c in _COLUMNS)} FROM read_parquet(?)
    WHERE hash(trade_id) IN (SELECT h FROM repeated) GROUP BY trade_id)"""


def _index_prefixes(schedule: dict[str, Any]) -> list[str]:
    return sorted({p for e in schedule["schedule"] if e.get("scope", {}).get("kind") == "ticker_prefix"
                   for p in e["scope"]["prefixes"]})


def _fee_table(schedule: dict[str, Any], keys: pl.DataFrame, dates: list[str]) -> pl.DataFrame:
    """(series, prefix, seg, role) -> (form, rate). seg -1 is the counterfactual."""
    rows = []
    for series, prefix in keys.iter_rows():
        for seg, as_of in [(-1, COUNTERFACTUAL_AS_OF), *enumerate(dates)]:
            for role in ("maker", "taker"):
                e = entry_for(schedule, role, as_of, market_ticker=prefix or "", series_ticker=series or None)
                rows.append((series, prefix, seg, role, e.get("form", "quadratic"), float(e["rate"])))
    return pl.DataFrame(rows, orient="row", schema={
        "series": pl.String, "prefix": pl.String, "seg": pl.Int32, "role": pl.String,
        "form": pl.String, "rate": pl.Float64})


def maker_margins(
    con: duckdb.DuckDBPyConnection, sources: Sequence[str], markets: pl.DataFrame,
    schedule: dict[str, Any], series_columns: Sequence[str], ribbon_rates: Sequence[float],
) -> dict[str, dict[str, Any]]:
    """`markets`: ticker, y (1.0 = YES) and one column per entry in
    `series_columns`. `sources`: parquet globs, one per month, together the whole
    tape. A month written in several parts can hold a fill twice; each trade_id is
    counted once, as TradeStore.iter_fills does."""
    dates = sorted({e["effective_from"] for e in schedule["schedule"]})
    prefixes = _index_prefixes(schedule)
    prefix = pl.lit("")
    for candidate in prefixes:
        prefix = pl.when(pl.col("ticker").str.starts_with(candidate)).then(pl.lit(candidate)).otherwise(prefix)
    mk = markets.select("ticker", pl.col("y").cast(pl.Float64), prefix.alias("prefix"),
                        *(pl.col(c).fill_null("").alias(f"s{i}") for i, c in enumerate(series_columns)))
    keys = pl.concat([mk.select(pl.col(f"s{i}").alias("series"), "prefix")
                      for i in range(len(series_columns))]).unique().sort("series", "prefix")
    con.register("mk_df", mk.to_arrow())
    con.execute("CREATE TEMP TABLE mk AS SELECT * FROM mk_df")
    con.register("fees_df", _fee_table(schedule, keys, dates).to_arrow())
    con.execute("CREATE TEMP TABLE fees AS SELECT * FROM fees_df")
    con.execute(_FEE)
    # Newest schedule date at or before the fill, compared as text exactly as
    # entry_for compares its as_of_ts.
    seg = "CASE " + " ".join(f"WHEN created_time >= '{d}' THEN {i}"
                             for i, d in reversed(list(enumerate(dates)))) + " END"
    cols = ", ".join(f"m.s{i}" for i in range(len(series_columns)))
    sides = f"""
        SELECT {cols}, m.prefix, f.seg, f.c,
               CASE WHEN v.yes THEN f.p ELSE 1::DOUBLE - f.p END AS price,
               CASE WHEN v.yes THEN m.y ELSE 1::DOUBLE - m.y END AS payout,
               CASE WHEN v.yes = (f.ts = 'yes') THEN 'taker' ELSE 'maker' END AS role
        FROM (SELECT ticker, count_fp::DOUBLE AS c, yes_price_dollars::DOUBLE AS p,
                     taker_outcome_side AS ts, {seg} AS seg
              FROM {_UNIQUE_FILLS}
              WHERE taker_outcome_side IN ('yes', 'no') AND yes_price_dollars > 0
                AND yes_price_dollars < 1 AND count_fp > 0 AND created_time IS NOT NULL) f
        JOIN mk m ON m.ticker = f.ticker
        CROSS JOIN (VALUES (true), (false)) v(yes)
        WHERE (CASE WHEN v.yes THEN f.p ELSE 1::DOUBLE - f.p END) >= 0.5::DOUBLE"""

    def ret(fee: str) -> str:
        return f"((g.payout - g.price - {fee} / g.c) / g.price)"

    sums = ["count(*)::DOUBLE AS n", "fsum((g.payout - g.price) / g.price) AS a",
            f"fsum({ret('fee(cf.form, cf.rate, g.c, g.price)')}) AS c"]
    joins = ["JOIN fees cf ON cf.series = g.s0 AND cf.prefix = g.prefix AND cf.seg = -1 AND cf.role = g.role"]
    for i in range(len(series_columns)):
        joins.append(f"JOIN fees e{i} ON e{i}.series = g.s{i} AND e{i}.prefix = g.prefix "
                     f"AND e{i}.seg = g.seg AND e{i}.role = g.role")
        sums.append(f"fsum({ret(f'fee(e{i}.form, e{i}.rate, g.c, g.price)')}) AS b{i}")
        sums.append(f"count(*) FILTER (WHERE g.role = 'maker' AND e{i}.rate > 0)::DOUBLE AS charged{i}")
        for j, rate in enumerate(ribbon_rates):
            # The ribbon replaces the rate of charging MAKER rows only.
            swept = f"fee(e{i}.form, CASE WHEN e{i}.rate > 0 THEN {rate!r}::DOUBLE ELSE 0::DOUBLE END, g.c, g.price)"
            sums.append(f"fsum({ret(swept)}) FILTER (WHERE g.role = 'maker') AS r{i}_{j}")
    sql = f"SELECT g.role, {', '.join(sums)} FROM ({sides}) g {' '.join(joins)} GROUP BY g.role"

    per_month = []
    for source in sources:
        con.execute(_REPEATED, [source])
        per_month.append(con.execute(sql, [source, source]).pl())
    total = pl.concat(per_month, how="vertical_relaxed")
    by_role = {r["role"]: r for r in total.group_by("role").agg(pl.exclude("role").sum()).to_dicts()}
    maker, taker = by_role["maker"], by_role["taker"]

    def margin(m: float, t: float) -> float:
        return m / maker["n"] - t / taker["n"]

    return {
        name: {
            "layer_a": margin(maker["a"], taker["a"]), "layer_b": margin(maker[f"b{i}"], taker[f"b{i}"]),
            "layer_c": margin(maker["c"], taker["c"]),
            "n_maker": int(maker["n"]), "n_taker": int(taker["n"]),
            "n_maker_charged": int(maker[f"charged{i}"] or 0),
            "ribbon": [margin(maker[f"r{i}_{j}"], taker[f"b{i}"]) for j in range(len(ribbon_rates))],
        }
        for i, name in enumerate(series_columns)
    }
