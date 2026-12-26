"""Run docs/analysis_plan.md Addendum 7 and write its two outputs.

    reports/r2/decomposition_v2.json   every number
    reports/r2/decomposition_v2.md     the reading version

Reads data/pooled_panel.parquet, the panel `kmt r2` was fitted on (built by
tools/run_event_study.py), and refuses to run if its row counts differ from the
locked artifact. Writes nothing else: verdict_lock.json, the paper, the README
and the SSRN text are left alone by design.

The one input not on that panel is the price 24 hours before CLOSE (sensitivity
4b). Panel lookback day 1 is 24 hours before the LAST TRADE, which for a market
that went quiet is a different instant, so 4b goes back to the tape. The result
is cached in data/ (gitignored, regenerable).

Usage:
    python tools/run_decomposition_v2.py --build-24h   # only build the 24h cache
    python tools/run_decomposition_v2.py --check-24h   # compare it with TradeStore
    python tools/run_decomposition_v2.py               # everything
    python tools/run_decomposition_v2.py --render      # only the .md, from the JSON
"""

from __future__ import annotations

import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import polars as pl

from kalshi_mt.r1.regression import fit_mz_regression
from kalshi_mt.r2.decomposition_v2 import N_DRAWS, SEED, decompose_measured
from kalshi_mt.store.parquet import TradeStore
from kalshi_mt.util import PROJECT_ROOT, load_config

PANEL = PROJECT_ROOT / "data" / "pooled_panel.parquet"
PANEL_24H = PROJECT_ROOT / "data" / "panel_24h_before_close.parquet"
LOCK = PROJECT_ROOT / "reports" / "r2" / "verdict_lock.json"
CATALOG = PROJECT_ROOT / "data" / "series_fee_catalog.json"
OUT_JSON = PROJECT_ROOT / "reports" / "r2" / "decomposition_v2.json"
OUT_MD = OUT_JSON.with_suffix(".md")
DAY = 86_400
# Leaves room for the rest of the machine; the query is aggregate-only and spills.
MEMORY_GB, THREADS = 6, 8
MIN_CLUSTERS = 50


def last_prices(contracts: pl.DataFrame) -> pl.DataFrame:
    """Last trade at or before `ref_epoch`, one ref per ticker.

    Same answer as TradeStore.last_trade_at_or_before (`--check-24h` compares
    them), different plan. That method batches tickers and rescans the whole
    tape for every batch, which for 424,646 contracts is 170 scans. With one ref
    per ticker no ASOF join is needed: find each ticker's last instant, then
    read the price at that instant. Two scans, month by month.

    The tie-break is the panel's own: smallest trade_id within the instant.
    """
    store = TradeStore(load_config()["storage"]["parquet_dir"])
    con = store._aggregate_connection()
    con.execute(f"SET memory_limit = '{MEMORY_GB}GB'")
    con.execute(f"SET threads = {THREADS}")
    con.register("refs_df", contracts.select("ticker", "ref_epoch").to_arrow())
    con.execute("CREATE TEMP TABLE refs AS SELECT * FROM refs_df")
    con.execute("CREATE TEMP TABLE hit(ticker VARCHAR, e BIGINT)")
    tape = """(SELECT ticker, trade_id, yes_price_dollars AS price,
                      CAST(epoch(CAST(created_time AS TIMESTAMPTZ)) AS BIGINT) AS e
               FROM read_parquet(?)
               WHERE yes_price_dollars IS NOT NULL AND created_time IS NOT NULL)"""
    paths = [str(store.base / f"month={m}" / "*.parquet") for m in store.months_on_disk()]
    for path in paths:
        con.execute(f"INSERT INTO hit SELECT t.ticker, max(t.e) FROM {tape} t JOIN refs r "
                    "ON t.ticker = r.ticker AND t.e <= r.ref_epoch GROUP BY t.ticker", [path])
    con.execute("CREATE TEMP TABLE last AS SELECT ticker, max(e) AS e FROM hit GROUP BY ticker")
    out = [
        con.execute(f"SELECT t.ticker, arg_min(t.price, t.trade_id) AS p24, t.e AS trade_epoch "
                    f"FROM {tape} t JOIN last l ON t.ticker = l.ticker AND t.e = l.e "
                    "GROUP BY t.ticker, t.e", [path]).pl()
        for path in paths
    ]
    return pl.concat(out)


def _contracts() -> pl.DataFrame:
    return (pl.read_parquet(PANEL).unique(subset=["ticker"]).sort("ticker")
            .with_columns((pl.col("close_time_epoch") - DAY).alias("ref_epoch")))


def build_24h_panel() -> pl.DataFrame:
    """One row per contract: last trade at or before close_time - 24h."""
    contracts, t0 = _contracts(), time.time()
    prices = last_prices(contracts)
    if prices["ticker"].n_unique() != len(prices):
        raise SystemExit("a contract came back with more than one last trade")
    panel = (
        contracts.join(prices, on="ticker", how="inner")
        .with_columns(pl.col("p24").alias("p"), pl.lit(1, dtype=pl.Int64).alias("lookback_day"))
        .drop("p24", "count_fp", "taker_outcome_side", "ref_epoch")
        .sort("ticker")
    )
    panel.write_parquet(PANEL_24H)
    print(f"  {len(panel):,} of {len(contracts):,} contracts have a trade by close - 24h "
          f"({time.time() - t0:.0f}s)")
    return panel


def check_24h(n: int = 2_500, seed: int = 0) -> int:
    """Compare the cache with TradeStore.last_trade_at_or_before on a sample."""
    sample = _contracts().sample(n, seed=seed)
    refs = [(t, 1, e) for t, e in sample.select("ticker", "ref_epoch").iter_rows()]
    old = {t: (v[0], v[1]) for (t, _), v in
           TradeStore(load_config()["storage"]["parquet_dir"]).last_trade_at_or_before(refs).items()}
    cached = pl.read_parquet(PANEL_24H).filter(pl.col("ticker").is_in(sample["ticker"].to_list()))
    new = {t: (p, e) for t, p, e in cached.select("ticker", "p", "trade_epoch").iter_rows()}
    print(f"  {len(old):,} of {n:,} sampled contracts priced; identical: {old == new}")
    return 0 if old == new else 1


def _epoch(*ymd: int) -> int:
    return int(datetime(*ymd, tzinfo=UTC).timestamp())


PRE_START, SPLIT, POST_END = _epoch(2021, 1, 1), _epoch(2025, 5, 1), _epoch(2026, 7, 1)
Y2024, Y2025 = _epoch(2024, 1, 1), _epoch(2025, 1, 1)
PUBLICATION, OCTOBER = _epoch(2025, 9, 8), _epoch(2025, 10, 1)
CLOSE = pl.col("close_time_epoch")


def windows(panel: pl.DataFrame) -> tuple[pl.DataFrame, pl.DataFrame]:
    return (panel.filter((CLOSE >= PRE_START) & (CLOSE < SPLIT)),
            panel.filter((CLOSE >= SPLIT) & (CLOSE < POST_END)))


def map_unmapped(panel: pl.DataFrame) -> tuple[pl.DataFrame, dict[str, object]]:
    """Addendum 7 E.3 with its clarification: event-ticker prefix -> series ->
    Kalshi's own category. Names only."""
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))["series"]
    lookup = {s: v.get("category") for s, v in catalog.items() if v.get("category")}
    prefix = pl.col("event_ticker").str.split("-").list.first()
    mapped = panel.with_columns(
        pl.coalesce("category", prefix.replace_strict(lookup, default=None, return_dtype=pl.String))
        .alias("category_mapped"), prefix.alias("prefix"),
    )
    was_null = mapped.filter(pl.col("category").is_null())
    contracts = was_null.unique(subset=["ticker"])
    n_post = panel.filter(CLOSE >= SPLIT)
    def by(col: str, limit: int) -> list[dict[str, object]]:
        rows = was_null.group_by(col).agg(
            pl.col("ticker").n_unique().alias("contracts"), pl.len().alias("rows"),
            pl.col("event_ticker").n_unique().alias("events"),
        )
        return rows.sort(["contracts", col], descending=[True, False]).head(limit).to_dicts()
    description = {
        "contracts": len(contracts), "rows": len(was_null),
        "share_of_post_contracts": len(contracts) / n_post["ticker"].n_unique(),
        "share_of_post_rows": len(was_null) / len(n_post),
        "in_pre": int((contracts["close_time_epoch"] < SPLIT).sum()),
        "missing_series_ticker": int(contracts["series_ticker"].null_count()),
        "still_unmapped": int(contracts["category_mapped"].null_count()),
        "by_category": by("category_mapped", 50), "by_series": by("prefix", 15),
        "by_close_month": (
            contracts.with_columns(pl.from_epoch("close_time_epoch").dt.strftime("%Y-%m").alias("month"))
            .group_by("month").len("contracts").sort("month").to_dicts()
        ),
    }
    out = mapped.with_columns(pl.col("category_mapped").alias("category")).drop("category_mapped", "prefix")
    return out, description


def sports(panel: pl.DataFrame) -> dict[str, object]:
    s = panel.filter(pl.col("category") == "Sports")
    cuts = {
        "pre": (CLOSE >= PRE_START) & (CLOSE < SPLIT),
        "may_to_7sep_2025": (CLOSE >= SPLIT) & (CLOSE < PUBLICATION),
        "from_8sep_2025": (CLOSE >= PUBLICATION) & (CLOSE < POST_END),
        "may_to_sep_2025_calendar": (CLOSE >= SPLIT) & (CLOSE < OCTOBER),
        "from_oct_2025_calendar": (CLOSE >= OCTOBER) & (CLOSE < POST_END),
        "post": (CLOSE >= SPLIT) & (CLOSE < POST_END),
    }
    out = {}
    for name, cut in cuts.items():
        fit = fit_mz_regression(s.filter(cut))
        out[name] = None if fit is None else {
            "n": fit.n, "events": fit.n_clusters, "psi": fit.psi, "se": fit.psi_se,
            "ci_lo": fit.psi - 1.96 * fit.psi_se, "ci_hi": fit.psi + 1.96 * fit.psi_se,
        }
    return out


def by_lookback(pre: pl.DataFrame, post: pl.DataFrame) -> dict[str, object]:
    """Not in Addendum 7: a descriptive split added after E4a, to check directly
    that day-0 and earlier rows disagree instead of inferring it."""
    out = {}
    for name, cut in (("day_0", pl.col("lookback_day") == 0), ("days_1_to_10", pl.col("lookback_day") != 0)):
        fits = {"pre": fit_mz_regression(pre.filter(cut)), "post": fit_mz_regression(post.filter(cut))}
        out[name] = {k: {"n": f.n, "psi": f.psi, "se": f.psi_se} for k, f in fits.items()}
    return out


def run() -> dict[str, object]:
    panel = pl.read_parquet(PANEL)
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    pre, post = windows(panel)
    if (len(pre), len(post)) != (lock["r1_panel_n"], lock["r2_panel_n"]):
        raise SystemExit(f"panel is not the locked one: {len(pre):,} / {len(post):,}")
    panel_24h = pl.read_parquet(PANEL_24H) if PANEL_24H.exists() else build_24h_panel()
    no_day0 = panel.filter(pl.col("lookback_day") != 0)
    mapped, unmapped = map_unmapped(panel)

    thin_source = decompose_measured(pre, post, n_draws=1)["categories"]
    keep = sorted(c["category"] for c in thin_source
                  if min(c["clusters_pre"], c["clusters_post"]) >= MIN_CLUSTERS)
    dropped = sorted(c["category"] for c in thin_source if c["category"] not in keep)
    enough = pl.col("category").is_in(keep)

    samples = {
        "primary": (pre, post),
        "e1_pre_is_2024": (pre.filter((CLOSE >= Y2024) & (CLOSE < Y2025)), post),
        "e2_thin_categories_dropped": (pre.filter(enough), post.filter(enough)),
        "e3_unmapped_mapped": windows(mapped),
        "e4a_no_lookback_day_0": windows(no_day0),
        "e4b_24h_before_close": windows(panel_24h),
    }
    specs = {}
    for name, (a, b) in samples.items():
        t0 = time.time()
        specs[name] = decompose_measured(a, b)
        e = specs[name]["estimates"]
        print(f"  {name}: A {e['A']['point']:+.4f} [{e['A']['ci_lo']:+.4f}, {e['A']['ci_hi']:+.4f}]  "
              f"C1 {e['C1']['point']:+.4f} C2 {e['C2']['point']:+.4f}  {time.time() - t0:.0f}s", flush=True)
    return {
        "specification": "docs/analysis_plan.md Addendum 7",
        "status": "post hoc; specification committed before these numbers were computed",
        "computed_ts": datetime.now(UTC).isoformat(timespec="seconds"),
        "bootstrap": {"draws": N_DRAWS, "seed": SEED, "unit": "event", "interval": "percentile 2.5-97.5"},
        "e2_dropped_categories": dropped,
        "unmapped": unmapped,
        "by_lookback_not_in_spec": by_lookback(pre, post),
        "specs": specs,
        "sports": {
            "full_panel": sports(panel), "no_lookback_day_0": sports(no_day0),
            "24h_before_close": sports(panel_24h),
            "full_panel_unmapped_mapped": sports(mapped),
            "no_lookback_day_0_unmapped_mapped": sports(mapped.filter(pl.col("lookback_day") != 0)),
        },
    }


SPEC_LABELS = {
    "primary": "**Primary**",
    "e1_pre_is_2024": "E1. PRE is calendar 2024",
    "e2_thin_categories_dropped": "E2. Categories under 50 events dropped",
    "e3_unmapped_mapped": "E3. Unmapped markets mapped",
    "e4a_no_lookback_day_0": "E4a. Without lookback day 0",
    "e4b_24h_before_close": "E4b. One price, 24h before close",
}
SPORTS_COLUMNS = {
    "pre": "PRE", "may_to_7sep_2025": "1 May – 7 Sep 2025", "from_8sep_2025": "from 8 Sep 2025",
    "may_to_sep_2025_calendar": "May – Sep 2025", "from_oct_2025_calendar": "from Oct 2025",
}


def render(r: dict) -> str:
    """The reading version. Every number comes from the JSON; the sentences around
    them were written after reading it, so check them if the inputs ever change."""
    def num(x: float, d: int = 4) -> str:
        return f"{x:+.{d}f}".replace("-", "−")

    def ci(v: dict, d: int = 4) -> str:
        return f"[{num(v['ci_lo'], d)}, {num(v['ci_hi'], d)}]"

    def est(spec: str, key: str) -> str:
        v = r["specs"][spec]["estimates"][key]
        return f"{num(v['point'])} {ci(v)}"

    primary = r["specs"]["primary"]
    e, u, analytic = primary["estimates"], r["unmapped"], primary["analytic_A"]
    e24, e2024 = r["specs"]["e4b_24h_before_close"], r["specs"]["e1_pre_is_2024"]
    sports_2024 = next(c for c in e2024["categories"] if c["category"] == "Sports")
    sports_row = next(c for c in primary["categories"] if c["category"] == "Sports")
    p = lambda k: num(e[k]["point"])  # noqa: E731

    rows = [
        ("**A**, the total", "A"), ("A on common categories", "A_common"),
        ("E_post, categories only in POST", "E_post"),
        ("**C1**, composition, at POST behaviour", "C1"), ("**W1**, within, at the PRE mix", "W1"),
        ("**C2**, composition, at PRE behaviour", "C2"), ("**W2**, within, at the POST mix", "W2"),
        ("**C midpoint**", "C_mid"), ("**W midpoint**", "W_mid"),
    ]
    main_table = "\n".join(f"| {label} | {p(k)} | {ci(e[k])} |" for label, k in rows)

    sens = []
    for name, label in SPEC_LABELS.items():
        s = r["specs"][name]
        x = s["estimates"]
        cells = " | ".join(num(x[k]["point"]) for k in ("C1", "W1", "C2", "W2"))
        # Addendum 8's note, item 4: E1's midpoint intervals mix two definitions.
        mids = ["withdrawn"] * 2 if name == "e1_pre_is_2024" else [
            f"{num(x[k]['point'])} {ci(x[k])}" for k in ("C_mid", "W_mid")]
        sens.append(
            f"| {label} | {s['n_pre']:,} / {s['n_post']:,} | {num(x['A']['point'])} {ci(x['A'])} | {cells} | "
            f"{' | '.join(mids)} | "
            f"{'yes' if s['rule_d']['percentage_allowed'] else 'no'} |"
        )

    sport = []
    for key, label in (("full_panel", "Full panel"), ("no_lookback_day_0", "Without day 0"),
                       ("24h_before_close", "24h before close")):
        t = r["sports"][key]
        sport.append(f"| {label} | " + " | ".join(
            f"{num(t[c]['psi'], 3)} ({t[c]['se']:.3f})" for c in SPORTS_COLUMNS) + " |")

    cats = "\n".join(
        f"| {c['category']} | {c['share_pre']:.1%} | {c['share_post']:.1%} | "
        f"{'—' if c['psi_pre'] is None else num(c['psi_pre'], 3)} | "
        f"{'—' if c['psi_post'] is None else num(c['psi_post'], 3)} | "
        f"{c['clusters_pre']:,} / {c['clusters_post']:,} |"
        for c in primary["categories"] if max(c["share_pre"], c["share_post"]) >= 0.01
    )
    mapped = "\n".join(f"| {c['category_mapped']} | {c['contracts']:,} | {c['rows']:,} |"
                       for c in u["by_category"])
    late = sum(m["contracts"] for m in u["by_close_month"] if m["month"] in ("2026-05", "2026-06"))
    mve = sum(s["contracts"] for s in u["by_series"] if s["prefix"].startswith("KXMVE"))
    d0, d1 = r["by_lookback_not_in_spec"]["day_0"], r["by_lookback_not_in_spec"]["days_1_to_10"]
    fs, nd, h24 = (r["sports"][k] for k in ("full_panel", "no_lookback_day_0", "24h_before_close"))

    return f"""# Composition decomposition, recomputed

Specification: [`docs/analysis_plan.md`](../../docs/analysis_plan.md), Addendum 7. Post hoc: the
published result was already known to be wrong. The specification and the reporting rule were committed
before any number below was computed. Full output: [`decomposition_v2.json`](decomposition_v2.json).

**Read with [`second_pass.md`](second_pass.md)** (note of 2026-12-26). It repairs the missing series, and shows that the
sign of ψ depends on when the price is taken in both periods, which limits what results 3 and 4 below can support.

ψ is the Mincer–Zarnowitz slope of (Y−P) on P. Positive means favorite–longshot bias, negative means the
reverse. PRE is 2021-01 → 2025-04, POST is 2025-05 → 2026-06. Brackets are 95% event-bootstrap intervals
({r['bootstrap']['draws']} draws, seed {r['bootstrap']['seed']}).

## Result

1. **The bias fell; the published total said it rose.** The pooled slope went from
   {p('psi_pre')} to {p('psi_post')}: **A = {p('A')} {ci(e['A'])}**, against a published "aggregate" of
   +0.0677. A is negative with an interval excluding zero in all six specifications.
2. **No percentage can be quoted. The composition share is not identified.** Rule D needs an interval for
   A that excludes zero, which holds, and C1 and C2 of the same sign, which fails: C1 = {p('C1')},
   C2 = {p('C2')}. It fails in every specification. "41%" has no replacement.
3. **The sign of the composition effect depends on which period's behaviour it is priced at**, and the
   reason is Sports. It went from {sports_row['share_pre']:.1%} to {sports_row['share_post']:.1%} of rows
   while its own slope went from {num(sports_row['psi_pre'], 3)} to {num(sports_row['psi_post'], 3)}. At
   PRE slopes, adding Sports raises ψ; at POST slopes it lowers it.
4. **Closing prices hide a reversed bias in POST.** Without lookback day 0 the POST slope is
   {est('e4a_no_lookback_day_0', 'psi_post')}; at 24 hours before close it is
   {est('e4b_24h_before_close', 'psi_post')}. The near-zero POST slope in the full panel mixes rows that
   point in opposite directions. On day 0 alone the slope went from {num(d0['pre']['psi'], 3)} to
   {num(d0['post']['psi'], 3)}; on days 1–10, from {num(d1['pre']['psi'], 3)} to {num(d1['post']['psi'], 3)}.
   Nearly all of the fall is in prices from before the last day. (This day-0 split was added after E4a and
   is not in Addendum 7.)

## Primary specification

{primary['n_pre']:,} PRE rows ({primary['events_pre']:,} events), {primary['n_post']:,} POST rows
({primary['events_post']:,} events).

| Quantity | Estimate | 95% interval |
|---|---|---|
{main_table}

C1 + W1 = C2 + W2 = A on common categories, exactly; adding E_post gives A. There is no PRE-only category.
The analytic event-clustered interval for A is [{num(analytic['ci_lo'])}, {num(analytic['ci_hi'])}].

The two orderings tell opposite stories. With the PRE mix held fixed, the slope did not change at all
(W1 = {p('W1')}) and the whole fall is composition. With the POST mix held fixed, the within term is more
than the whole fall (W2 = {p('W2')}) and composition pushed the other way. The midpoint puts composition at
about zero and the fall within categories, but it averages two disagreeing answers, so it is not a finding.

"Within" is not pure behaviour. Only category shares are held fixed, so it also contains changes in the
price distribution, horizon mix and series inside each category. And A compares two whole periods: it is
not the effect of the maker fee.

### Categories with at least 1% of rows in either period

| Category | Share PRE | Share POST | ψ PRE | ψ POST | Events PRE / POST |
|---|---|---|---|---|---|
{cats}

## Sensitivities

| Specification | Rows PRE / POST | A | C1 | W1 | C2 | W2 | C midpoint | W midpoint | % allowed |
|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(sens)}

- **E1: ignore C2 and W2.** Calendar 2024 has {sports_2024['rows_pre']} Sports rows from
  {sports_2024['clusters_pre']} event, and the POST mix gives them more than half the weight. Only A and W1 are usable, so rule D says nothing here.
  *Corrected 2026-12-26:* that event is absent from 37% of bootstrap draws, which changes the set of common categories, so the
  E1 intervals for ψ_POST(common), E_post, A_common, C1, C2, W2 and both midpoints are withdrawn (Addendum 8).
- **E2** drops {', '.join(r['e2_dropped_categories'])}.
- **E4b** keeps {e24['n_pre'] + e24['n_post']:,} contracts; the rest had no trade by 24 hours before close, and
  more of them are missing in POST than in PRE. The PRE slope there is {est('e4b_24h_before_close', 'psi_pre')}:
  at that horizon the PRE bias itself is not distinguishable from zero. Neither midpoint excludes zero, so
  the primary specification's "the fall is within categories" does not carry over.

## Sports slope

ψ with its event-clustered standard error.

| Prices | {' | '.join(SPORTS_COLUMNS.values())} |
|---|{'---|' * len(SPORTS_COLUMNS)}
{chr(10).join(sport)}

In PRE, Sports shows the ordinary bias, on only {fs['pre']['events']} events. From 8 September 2025 it is zero with day 0
({num(fs['from_8sep_2025']['psi'], 3)}) and clearly reversed without it ({num(nd['from_8sep_2025']['psi'], 3)}) or
at 24 hours before close ({num(h24['from_8sep_2025']['psi'], 3)}). For May to September the sign depends on the
price used. This is consistent with stale closing prices; it does not show that day-0 trades came after the
result was known, which was not tested.

## What the unmapped {u['share_of_post_contracts']:.1%} is

Ordinary markets whose event metadata was never fetched. All {u['contracts']:,} contracts
({u['share_of_post_rows']:.1%} of POST rows) lack both the category and the series ticker; none are in PRE,
and {late:,} closed in May or June 2026. The series can be read off the event ticker, and every one is in Kalshi's own
catalog, so none stay unmapped. {mve:,} are multi-event combination markets (`KXMVE…`), which Kalshi files
under Exotics.

| Kalshi category | Contracts | Rows |
|---|---|---|
{mapped}

Mapping them leaves A unchanged, since the rows are the same, and barely moves the components (E3).

## What this does not touch

**Section numbers here are those of the first version of Paper A** (note of 2026-12-26, Addendum 10). Of the two fits it called a
difference-in-differences, only the two-way fixed-effects one is; the clean-controls one has no baseline. See
[`fee_baseline.md`](fee_baseline.md).

The difference-in-differences (§6.1), the event study (§6.3) and the maker margin (§6.6) **do not import
`decompose`**: loading `r2/did.py`, `r2/maker_margin.py` and `fees/ribbon.py` does not load
`r2/decomposition.py`. The locked verdicts use the within term only, never the between term or the total.
`verdict_lock.json` and the old module are unchanged.

## Found on the way, not fixed

**The missing series ticker does reach those results by another route.** `r2/did.py` treats a row with no
series as never charged a maker fee. With the series recovered, 6,938 of these rows were charged on their
closing date, so the DiD and the event study counted them as controls: 141,708 treated rows instead of
148,646. The number of treated series stays 98. The net-of-own-era-fees layer of the maker margin looks fees
up by the same field, so it can miss maker fees on these markets; the gross layer cannot. None of these
estimates was rerun, so the size of the effect is unknown.

**The text now contradicts the measurement.** Beyond the 41% itself, the paper (abstract, introduction, §4.2, §4.3,
conclusion, Appendix A), the README and the SSRN abstract rest on it, and §4.3 says a naive before/after
comparison shows the bias strengthening. Measured, it shows the bias weakening. Nothing was edited, as
instructed.

**Citation to check.** Shah (2026, SSRN 7658058), given as the source for E4, was not found in a search on
2026-12-26.

## Checks

- Components recomputed on the real panel by row-level weighted least squares, outside the module: agree to 1e-13,
  primary and E4b.
- A is compared with a row-level clustered OLS on every run, and the run stops if they differ.
- On a synthetic panel where weights and slopes both change, the old formula gives +0.072 where the
  weighted slope fell by 0.060. The new pairs match the independent total to 1e-10.
- The 24-hour prices come from a new query. On 2,500 sampled contracts it returned exactly what the existing
  tape function returns.

Reproduce: `python tools/run_decomposition_v2.py` (about a minute, plus a minute to build the 24-hour prices the
first time).
"""


if __name__ == "__main__":
    if "--build-24h" in sys.argv:
        build_24h_panel()
    elif "--check-24h" in sys.argv:
        raise SystemExit(check_24h())
    else:
        if "--render" not in sys.argv:
            OUT_JSON.write_text(json.dumps(run(), indent=2, allow_nan=False) + "\n", encoding="utf-8")
        OUT_MD.write_text(render(json.loads(OUT_JSON.read_text(encoding="utf-8"))), encoding="utf-8")
        print(f"written {OUT_JSON.relative_to(PROJECT_ROOT)} and {OUT_MD.name}")
