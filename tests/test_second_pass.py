"""Addendum 8's replacements for slow code, pinned against the code they replace."""

from __future__ import annotations

import random

import polars as pl
import pytest

from kalshi_mt.fees.schedule import load_fee_schedule
from kalshi_mt.r1.panel import PANEL_SCHEMA
from kalshi_mt.r2.did import treated_flags
from kalshi_mt.r2.maker_margin import compute_maker_margin_ge_50c
from kalshi_mt.r2.maker_margin_sql import maker_margins
from kalshi_mt.r2.series_repair import repair_series
from kalshi_mt.store.last_trades import last_trades
from kalshi_mt.store.parquet import TRADE_SCHEMA, TradeStore


def _fill(i, ticker, when, price, count=1.0, taker="yes"):
    row = dict.fromkeys(TRADE_SCHEMA)
    row.update(trade_id=f"t{i:06d}", ticker=ticker, created_time=when, yes_price_dollars=price,
               count_fp=count, taker_outcome_side=taker)
    if "no_price_dollars" in row:
        row["no_price_dollars"] = 1.0 - price
    return row


@pytest.fixture
def schedule():
    return load_fee_schedule()


@pytest.fixture
def charged_series(schedule):
    """One series charged under every maker schedule since the first."""
    lists = [set(e["scope"]["series"]) for e in schedule["schedule"]
             if e["role"] == "maker" and e["scope"]["kind"] == "series"]
    return sorted(set.intersection(*lists))[0]


@pytest.fixture
def tape(tmp_path, charged_series):
    """Fills across every schedule date, both forms of the maker fee, an index
    market, fractional and large orders, and prices on both sides of 50c."""
    rng = random.Random(4)
    tickers = {f"{charged_series}-A": charged_series, "KXNOTCHARGED-B": "KXNOTCHARGED",
               "INXD-C": "KXINX", f"{charged_series}-LOST": None}
    days = ["2024-03-01", "2025-05-12", "2025-05-13", "2025-06-04", "2025-06-05", "2025-07-07",
            "2025-07-08", "2025-09-02", "2025-09-17", "2026-02-01"]
    rows = [
        _fill(i, rng.choice(list(tickers)), f"{rng.choice(days)}T{rng.randrange(24):02d}:00:0{i % 10}Z",
              rng.choice([0.01, 0.055, 0.35, 0.5, 0.62, 0.97, 0.999]),
              rng.choice([1.0, 3.0, 0.5, 17.0, 250.0, 1234.56]), rng.choice(["yes", "no"]))
        for i in range(3000)
    ]
    store = TradeStore(tmp_path / "parquet")
    store.append(rows)
    store.append(rows[:200])  # a refetched batch: a second part repeating the same fills
    outcome = {t: rng.choice(["yes", "no"]) for t in tickers}
    return store, tickers, outcome


def test_sql_margin_equals_the_per_fill_loop_layer_by_layer(tape, schedule, charged_series):
    store, tickers, outcome = tape
    repaired = {t: s or charged_series for t, s in tickers.items()}
    markets = pl.DataFrame({
        "ticker": list(tickers), "y": [1.0 if outcome[t] == "yes" else 0.0 for t in tickers],
        "stored": list(tickers.values()), "repaired": list(repaired.values()),
    }, schema_overrides={"stored": pl.String})
    sources = [str(store.base / f"month={m}" / "*.parquet") for m in store.months_on_disk()]
    rates = [0.0, 0.0175, 0.02625]
    got = maker_margins(store._aggregate_connection(), sources, markets, schedule, ["stored", "repaired"], rates)
    for name, series in (("stored", tickers), ("repaired", repaired)):
        want = compute_maker_margin_ge_50c(store.read_all(), outcome, series, schedule, set(tickers))
        assert got[name]["n_maker"] == want.n_maker_a and got[name]["n_taker"] == want.n_taker_a
        assert want.gap_excluded_b == 0
        for layer in ("layer_a", "layer_b", "layer_c"):
            assert got[name][layer] == pytest.approx(getattr(want, layer), abs=1e-12), (name, layer)
        for rate, margin in zip(rates, got[name]["ribbon"], strict=True):
            swept = {**schedule, "schedule": [
                {**e, "rate": rate} if e["role"] == "maker" and e["form"] != "none" else e
                for e in schedule["schedule"]]}
            want_r = compute_maker_margin_ge_50c(store.read_all(), outcome, series, swept, set(tickers))
            assert margin == pytest.approx(want_r.layer_b, abs=1e-12), (name, rate)
    # The lost series is the whole difference, and it shows only net of fees.
    assert got["repaired"]["n_maker_charged"] > got["stored"]["n_maker_charged"]
    assert got["repaired"]["layer_b"] != got["stored"]["layer_b"]
    assert got["repaired"]["layer_a"] == got["stored"]["layer_a"]


def test_last_trades_equals_the_asof_join(tape):
    store, tickers, _ = tape
    instants = {"early": 1709251200, "mid": 1749340800, "late": 1790000000}
    refs = pl.DataFrame({"ticker": list(tickers), **{k: [v] * len(tickers) for k, v in instants.items()}})
    got = {(t, ref): (p, e) for t, ref, p, e in last_trades(store, refs).iter_rows()}
    want = store.last_trade_at_or_before(
        [(t, i, e) for t in tickers for i, e in enumerate(instants.values())])
    names = list(instants)
    assert got == {(t, names[i]): (v[0], v[1]) for (t, i), v in want.items()}


def test_last_trades_breaks_ties_like_the_panel_and_skips_null_refs(tmp_path):
    store = TradeStore(tmp_path / "parquet")
    when = "2025-06-01T00:00:00Z"
    store.append([_fill(2, "A", when, 0.40), _fill(1, "A", when, 0.60), _fill(3, "B", when, 0.10)])
    refs = pl.DataFrame({"ticker": ["A", "B"], "x": [1790000000, None], "y": [0, 1790000000]})
    assert last_trades(store, refs).select("ticker", "ref", "price").rows() == [("A", "x", 0.60), ("B", "y", 0.10)]


def test_last_trades_by_taker_side_equals_the_asof_join_on_that_side_alone(tmp_path, tape):
    store, tickers, _ = tape
    at = 1749340800
    refs = pl.DataFrame({"ticker": list(tickers), "any": at, "y": at, "n": at})
    got = {(t, ref): (p, e) for t, ref, p, e in last_trades(store, refs, sides={"y": "yes", "n": "no"}).iter_rows()}
    everything = store.read_all()
    want = {}
    for ref, side in (("any", None), ("y", "yes"), ("n", "no")):
        part = TradeStore(tmp_path / f"only_{ref}")
        rows = everything if side is None else everything.filter(pl.col("taker_outcome_side") == side)
        part.append(rows.select(list(TRADE_SCHEMA)).to_dicts())
        want |= {(t, ref): (v[0], v[1]) for (t, _), v in
                 part.last_trade_at_or_before([(t, 0, at) for t in tickers]).items()}
    assert got == want
    # The unrestricted last trade is always one of the two.
    assert all(got[t, "any"][1] == max(got[t, s][1] for s in ("y", "n") if (t, s) in got) for t in tickers)
    with pytest.raises(ValueError):
        last_trades(store, refs, sides={"y": "ask"})


def _row(ticker, event, series, category, close=1752000000):
    return dict(zip(PANEL_SCHEMA, [ticker, event, series, 0, category, close, "yes", 1.0, 0.5,
                                   "tape", 1.0, "yes"], strict=True))


def test_repair_fills_only_what_is_missing_and_only_from_the_catalog(schedule, charged_series):
    catalog = {charged_series: {"category": "Sports"}, "KXOTHER": {"category": "Politics"}}
    panel = pl.DataFrame([
        _row("a", f"{charged_series}-25JUL08", None, None),
        _row("b", "KXUNKNOWN-1", None, None),
        _row("c", "OLDNAME-1", "KXOTHER", "Stored"),
    ], schema=PANEL_SCHEMA)
    out = repair_series(panel, catalog)
    assert out["series_ticker"].to_list() == [charged_series, None, "KXOTHER"]
    assert out["category"].to_list() == ["Sports", None, "Stored"]
    # The defect: a charged market whose series was lost counted as a control.
    assert treated_flags(panel, schedule)[0].tolist() == [0.0, 0.0, 0.0]
    assert treated_flags(out, schedule)[0].tolist() == [1.0, 0.0, 0.0]
