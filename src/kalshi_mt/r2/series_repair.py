"""Recover the series and category of markets Pass 1 never resolved
(docs/analysis_plan.md Addendum 7 E.3 and its clarification, used by Addendum 8 A).

59,369 in-scope contracts have neither. That is not only a labelling gap: the
maker fee is scoped to a list of SERIES, so r2/did.py reads a missing series as
"never charged" and files the row with the controls.

The rule consults names only: series = `event_ticker` up to the first hyphen,
category = Kalshi's own catalog entry for that series. Values already present are
never overwritten.
"""

from __future__ import annotations

from typing import Any

import polars as pl


def repair_series(panel: pl.DataFrame, catalog: dict[str, dict[str, Any]]) -> pl.DataFrame:
    """`catalog` is data/series_fee_catalog.json's "series" object. A prefix the
    catalog does not know is not a series we can vouch for, so it stays null."""
    prefix = pl.col("event_ticker").str.split("-").list.first()
    known = pl.when(prefix.is_in(list(catalog))).then(prefix)
    lookup = {s: v["category"] for s, v in catalog.items() if v.get("category")}
    return panel.with_columns(pl.coalesce("series_ticker", known).alias("series_ticker")).with_columns(
        pl.coalesce(
            "category",
            pl.col("series_ticker").replace_strict(lookup, default=None, return_dtype=pl.String),
        ).alias("category")
    )
