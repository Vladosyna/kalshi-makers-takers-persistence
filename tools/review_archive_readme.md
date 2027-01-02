# Code and data for "Which Price, Which Mix?"

Anonymous copy for review: the code, the plan with its amendments, the archived fee schedules and every result file. Nothing here
places orders, and no account or key is needed.

<!-- without prices -->
**The prices are not in this copy.** They come from Kalshi's public interface. Kalshi's Developer Agreement requires written permission
to share them, which we have requested. Until it is given, the copy contains the code that collects the prices and not the prices
themselves. So there are two levels at which the paper can be checked:

| Level | What it shows | What it needs |
|---|---|---|
| The result files | Every number in the paper is the one in the result files, both figures are drawn from them, and the code passes its tests | This folder, a few minutes |
| The prices | The result files follow from the prices | Ten files in `data/` that have to be collected first, which takes weeks |

<!-- end -->
## Check the paper against the result files

Python 3.12 or later and [uv](https://docs.astral.sh/uv/). Run from this folder:

```bash
uv sync                                          # the exact versions in uv.lock
uv run python tools/paper_a_checks.py            # seconds: every number in the text and tables against the result files
uv run python tools/make_paper_figures.py out    # both figures, drawn from the result files
uv run pytest                                    # the tests of the code, about a minute, no network
```

## Recompute the result files from the prices

<!-- without prices -->
This needs the ten files listed under "The prices". Without them the command stops and names what is missing.

<!-- end -->
```bash
uv run python tools/reproduce_paper_a.py         # about 10 minutes and 9 GB of memory
```

It runs the functions that produced the stored results and prints the largest difference to them. The bootstraps are seeded. On our
machine (16 cores, Python 3.12) and with our prices the largest difference is below 1e-11.
The fee regression on the scheduled clock prints a warning about a square root: the variance of the slope in the first calendar month is
zero up to rounding. No reported number uses it. `--list` names the parts, `--part NAME` runs one.

## Where each result is

The result files are all here. The last column says what recomputes a result: a part of `reproduce_paper_a.py`, which needs the prices, or
something that needs more than the prices.

| In the paper | Result file | Recomputed by |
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
| Section 7.1, the fee | `docs/sources/fees/version_history.json`, `data/fees.yaml` | `tools/build_fees_yaml.py`, from the schedules here and `series_fee_catalog.json` |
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

## The prices

<!-- with prices -->
All ten files come from Kalshi's public interface and are included for review.

<!-- end -->
Prices are in dollars for the YES side, so 0.01 is one cent, and outcomes are 1 or 0. The tables give slopes, which have no unit, so
nothing has to be converted. Times are seconds since 1970, UTC. `ticker` is the contract, `event_ticker` the
event, both as on Kalshi.

| File in `data/` | One row is | Main columns | Made by step |
|---|---|---|---|
| `pooled_panel.parquet` | a contract on one of the eleven days of the standard sample | `lookback_day` (0 is the final trade), `p`, `y`, `category`, `series_ticker`, `close_time_epoch` | 4 |
| `panel_24h_before_close.parquet` | a contract 24 hours before the close | the same | 5 |
| `market_timing.parquet` | a contract | the time fields as the interface returned them | 6 |
| `series_fee_catalog.json` | a series | category and fee type | 7 |
| `second_pass/contracts.parquet`, `second_pass/clock_prices.parquet` | a contract; a contract at one moment | opening and close; `ref` (the moment), `price` (last trade at or before it), `trade_epoch` | 8 |
| `third_pass/contracts.parquet`, `third_pass/prices.parquet` | the same | the first also has expected and latest expiration and settlement | 9 |
| `third_pass/quote_sample.parquet`, `third_pass/open_quotes.parquet` | one of the 10,000 contracts of Section 5.3 | `bid`, `ask` and the time of the last hourly record | 10 |

## Collect the prices

Everything comes from the public interface, without an account. Kalshi's Developer Agreement applies to whoever collects.

**Work in a second copy of this folder.** Steps 3 and 4 also write `data/frozen_2024_mix.json`, `reports/r2/verdict_lock.json` and
`reports/r2/event_study.json`, which the comparison needs as they are here. When all steps are done, copy the ten files into `data/` of
this folder and run `reproduce_paper_a.py`.

```bash
# 1. All markets, their closing quotes, then the categories of those that pass the spread filter
uv run kmt step-zero                             # does the interface still serve what is needed
uv run kmt fetch pass1
uv run kmt fetch pass1 --resolve-max-spread 0.20 --resolve-batch-size 1000000
# 2. Every trade of the markets that pass the filters
uv run kmt fetch pass2
# 3. The filters for both periods, written to the database
uv run kmt build
uv run kmt r2
# 4 to 10. The ten files, one step a line
uv run python tools/run_event_study.py                    # about two hours for the panel
uv run python tools/run_decomposition_v2.py --build-24h
uv run python tools/fetch_market_timing.py                # about 3,000 requests
uv run python tools/fetch_series_fee_catalog.py
uv run python tools/run_second_pass.py --part prices
uv run python tools/run_third_pass.py --part prices
uv run python tools/fetch_open_quotes.py                  # 10,000 requests, about 40 minutes
```

Steps 1 and 2 take weeks at the rate in `config.yaml` and leave a market database of 15 GB and a trade tape of 12 GB (376,760,957 trades).
Every fetch can be stopped and started again and goes on where it was. Repeat steps 1 and 2 until they report no markets left,
apart from a few that the interface never answers for.

The list is the order of the steps, not the record of one run: we collected between July and December 2026 in many runs. A new collection
need not agree with ours to the last digit. Records may have changed since, and `series_fee_catalog.json` shows the fee type on the day it is
read, which for us was 28 July 2026.

## What is not here

<!-- without prices -->
- **The ten files of prices**, for the reason given at the top.
<!-- end -->
- **The trade tape and the market database**, which are too large. The results marked above need them, and so do steps 3, 4, 5, 8 and 9.
- **The engineering notes** that the plan calls `Claude.md` or "the spec". The plan restates what it takes from them.

## What was changed for review

Names, the repository address, commit ids, one local path and mentions of the author's other projects are removed or replaced by words.
Some passages about earlier drafts are shortened or reworded. Addendum 5 of the plan, which is about submission, is withheld. No number, specification, rule or date was changed.

The paper says which rules were committed, and which also made public, before the results they govern. That rests on the repository's
history, which would identify the author. It can be shown to the editor.

## License

- **The code and the result files** are under the MIT license in `LICENSE`.
- **The manuscript and its figures**, everything in `reports/final/`, are not. They are under
  [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/).
- **The copies of Kalshi's fee schedules** in `docs/sources/fees/` belong to Kalshi and are covered by neither.
<!-- with prices -->
- **The prices**, the ten files in `data/` listed above, belong to Kalshi too. Neither license covers them.
<!-- end -->
