# Code and data for "Which Price, Which Mix?"

Anonymous copy for review. Everything the paper states can be traced from here to a result file, and most of it can be
recomputed from the prices in `data/`. Nothing here places orders, and no account or key is needed.

## Check it

Python 3.12 or later and [uv](https://docs.astral.sh/uv/). Run from this folder:

```bash
uv sync                                          # the exact versions in uv.lock
uv run python tools/paper_a_checks.py            # seconds: every number in the text and tables against the result files
uv run python tools/reproduce_paper_a.py         # about 10 minutes and 9 GB of memory: the results from the prices
uv run python tools/make_paper_figures.py out    # both figures, drawn from the result files
uv run pytest                                    # the tests of the code, about a minute, no network
```

`reproduce_paper_a.py` runs the functions that produced the stored results and prints the largest difference to them. The
bootstraps are seeded. On our machine (16 cores, Python 3.12) the largest difference is below 1e-11.
The fee regression on the scheduled clock prints a warning about a square root: the variance of the slope in the first calendar month is
zero up to rounding. No reported number uses it. `--list` names the parts, `--part NAME` runs one.

## Where each result is

| In the paper | Result file | Part of `reproduce_paper_a.py` |
|---|---|---|
| Section 3, slopes by year | `reports/r1/r1_report.json` | `by_year` |
| Section 3, returns of makers and takers | `reports/r1/r1_report.json` | needs the trade tape |
| Section 3, filters and number of trades; Section 4.2, gaps | `reports/r1/sample_checks.json` | needs the trade tape |
| Section 4.3, prices beyond 1 and 99 cents | the same: `grid` | `grid` |
| Tables 2, 3 | `reports/r2/second_pass.json`: `same_contracts`, `day0` | `same_contracts`, `day0` |
| Table 4, Figure 1B | `reports/r2/third_pass.json`: `quotes` | `quotes` |
| Tables 5, 6, C3 | `reports/r2/decomposition_v2.json`: `specs` | `decomposition` |
| Section 6.1, sports as a share of contracts | `third_pass.json`: `coverage` | `coverage` |
| Tables 7, C1, Figure 1A | the same; `second_pass.json`: `b1`; `third_pass.json`: `scheduled` | `decomposition`, `b1`, `scheduled` |
| Section 7.1, the fee | `docs/sources/fees/version_history.json`, `data/fees.yaml` | built by `tools/build_fees_yaml.py` |
| Section 7.1, share of markets and volume reached | `reports/r2/fee_baseline.json`: `printed_lists` | needs the market database |
| Table 8 | `reports/r2/fee_baseline.json`; `third_pass.json`: `event_contrast` | `fee_*`, `did_*`, `event_contrast` |
| Table B1 | `second_pass.json`: `lock_checks`; `third_pass.json`: `publication` | `lock_checks`, `publication` |
| Table B2, Figure 2 | `second_pass.json`: `event_repaired` | `event_repaired` |
| Table C2 | `third_pass.json`: `sports`, `two_sided` | `sports`, `two_sided` |
| Appendix B, maker returns | `second_pass.json`: `margin` | needs the trade tape |

The parts `categories`, `metadata` and `field_check` are checks on the recovered categories and on the time fields. The paper
does not print them.

`verdict_lock.json`, `event_study.json` and `escalation_run.json` are results of August 2026 and were not rewritten when the
error described in Section 6.2 was found. The paper quotes two numbers from them, as the earlier and wrong ones.

The plan with its dated amendments is `docs/analysis_plan.md`. Appendix A of the paper refers to its addenda by number.

## The data

Prices are in dollars for the YES side, so 0.01 is one cent, and outcomes are 1 or 0. The tables give slopes, which have no unit, so
nothing has to be converted. Times are seconds since 1970, UTC. `ticker` is the contract, `event_ticker` the
event, both as on Kalshi.

| File in `data/` | One row is | Main columns |
|---|---|---|
| `pooled_panel.parquet` | a contract on one of the eleven days of the standard sample | `lookback_day` (0 is the final trade), `p`, `y`, `category`, `series_ticker`, `close_time_epoch` |
| `panel_24h_before_close.parquet` | a contract 24 hours before the close | the same |
| `second_pass/contracts.parquet`, `third_pass/contracts.parquet` | a contract | opening and close; the second file adds expected and latest expiration and settlement |
| `second_pass/clock_prices.parquet`, `third_pass/prices.parquet` | a contract at one moment | `ref` (the moment), `price` (last trade at or before it), `trade_epoch` |
| `third_pass/quote_sample.parquet`, `third_pass/open_quotes.parquet` | one of the 10,000 contracts of Section 5.3 | `bid`, `ask` and the time of the last hourly record |
| `market_timing.parquet` | a contract | the time fields as the interface returned them |
| `series_fee_catalog.json` | a series | category and fee type |
| `fees.yaml` | a version of the fee | rate, form, dates, series |

All of it comes from Kalshi's public interface and is included for review.

## What is not here

- **The trade tape** (376,760,957 trades, 12 GB) and **the market database** (15 GB). `uv run kmt fetch pass1` and `pass2` collect them
  again from the public interface, which takes weeks at a polite rate. The four results marked above need them, and so does
  reading the prices off the tape (part `prices` of `run_second_pass.py` and `run_third_pass.py`).
- **The engineering notes** that the plan calls `Claude.md` or "the spec". The plan restates what it takes from them.

## What was changed for review

Names, the repository address, commit ids, one local path and mentions of the author's other projects are removed or replaced by words.
Some passages about earlier drafts are shortened or reworded. Addendum 5 of the plan, which is about submission, is withheld. No number, specification, rule or date was changed.

The paper says which rules were committed, and which also made public, before the results they govern. That rests on the repository's
history, which would identify the author. It can be shown to the editor.
