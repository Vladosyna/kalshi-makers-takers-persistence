# Kalshi Makers & Takers: Replication and Persistence

Code, results and papers of a study of the **favorite–longshot bias** on Kalshi, a US
prediction market. The bias means that cheap contracts win less often than their prices
say, and expensive ones more often. Everything is rebuilt from Kalshi's public market
data: 376.8 million trades, from 2021 to June 2026.

The project began with a question that Bürgi, Deng & Whelan leave open in *Makers and
Takers: The Economics of the Kalshi Prediction Market* (2026; CEPR DP 20631, CESifo WP
12122, MPRA 126350). They document the bias through April 2025.

> Did it persist once Kalshi began to charge maker fees and the paper itself was public?

**The answer turned out to depend on which price of a contract is read, and on how the
contracts are mixed.** The same data, read literally, say that the bias persisted,
strengthened, appeared or was never there. That became the main paper.

## The papers

| | Status | Files |
|---|---|---|
| **A. *Which Price, Which Mix? Measuring the Favorite–Longshot Bias in a Growing Prediction Market*** | Revised version posted on 1 January 2027 as [SSRN 7364100](https://ssrn.com/abstract=7364100). Being prepared for the *International Journal of Forecasting* | [text](reports/final/paper_a_composition.md) · [PDF](reports/final/paper_a_composition.pdf) · [journal version](reports/final/paper_a_composition_journal.pdf) |
| **B. A replication of *Makers and Takers*** | Draft of August 2026, held until the original is published, because replication journals require that | [text](reports/final/paper_b_replication.md) |

### Paper A: which price, which mix

The bias is measured as a slope: the outcome net of the price, regressed on the price. A
positive slope is the favorite–longshot bias. Brackets are 95% intervals.

![The slope for contracts closed before and after May 2025, under seven rules for when the price is read, and for last trades against quoted midpoints](reports/final/figures/figure1.png)

- **The sign depends on when the price is read.** For contracts that closed before May 2025
  the slope is +0.025 [0.013, 0.037] on the usual sample, which counts back from the final
  trade, and −0.028 [−0.043, −0.014] a day after opening. On the same 26,444 contracts it
  is −0.028 a day after opening and +0.030 at the final trade.
- **Part of this is measurement.** Once the outcome is clear, a contract trades at 1 or 99
  cents, and that alone gives a slope of +0.020. Early last trades sit at the bid or the
  ask, and that noise gives a negative slope. After May 2025 the negative slope goes away
  on quoted midpoints. Before May 2025 the question stays open.
- **No share of the change can be called composition.** Sports went from 4% to 57% of
  prices. Valued at the later slopes the new mix lowered the overall slope, valued at the
  earlier ones it raised it.
- **The effect of the maker fee is not pinned down.** The fee was never exchange-wide. It
  was a surcharge on a printed list of series, revised four times in four months, so charged
  and uncharged series can be compared in the same months. The estimate is +0.015
  [−0.011, 0.040], and the interval includes zero on all four clocks tried.

> **Withdrawn.** The first version of Paper A (29 August 2026, same SSRN number) reported
> that 41% of a rise in the bias was composition, and a "tight null" of −0.0016 (0.0064) for
> the maker fee, with a transitory reduction after three to four months. The 41% came from a
> total that was never measured. The fee estimate dropped the baseline and was not a
> difference-in-differences. The event-study reading compared every month with one unusually
> high month. What replaced them is in [`analysis_plan.md`](docs/analysis_plan.md), Addenda 7
> to 10. `verdict_lock.json` and the reports built on it keep the old numbers as a record.

### Paper B: the replication

- **The central findings reproduce** on independently collected data: all five by-year slopes
  in sign and significance, a maker return at 50 cents or more of +2.09% against the
  published +2.6%, and the maker shares of both tails within half a percentage point.
- **Three things do not**, and the paper says so: the sample is 28% smaller and only part of
  the gap can be explained, the overall maker return is −1.33% against −9.64% although its
  parts match, and the filter that dropped 63 contracts cannot be rebuilt from any public field.
- **A check on the tape:** 95.7% of our closing prices match Kalshi's separately reported
  final price to the cent.

## The data

| | Before May 2025 | May 2025 to June 2026 | Together |
|---|---|---|---|
| Contracts in the sample | 33,222 | 391,424 | 424,646 |
| Prices in the standard sample | 124,732 | 1,205,713 | 1,330,445 |

The sample holds 375,535,880 of the 376,760,957 trades collected. Collection ended on
25 August 2026, and quotes and time fields for the last checks were added in December.

**In the repository:** every result file the papers rest on, the analysis plan, and two inputs
that may be useful on their own:

- [`data/fees.yaml`](data/fees.yaml), Kalshi's fee schedule from 2021 to 2026 as a dated step
  function, generated from [sixteen archived copies](docs/sources/fees/) of the exchange's own
  document. It includes two rules the original paper does not model: a taker rate of 0.14
  before August 2021, and half the usual rate for S&P 500 and Nasdaq-100 markets from
  September 2022.
- [`data/category_map_polymarket_kalshi.yaml`](data/category_map_polymarket_kalshi.yaml), rules
  that sort Polymarket questions into Kalshi's categories.

**Not in the repository: the prices.** They are Kalshi's data, and its
[Developer Agreement](https://kalshi.com/developer-agreement) (v1.1, section 3.1) requires
written permission to share them. Permission was requested on 1 January 2027.

## Check the results

Python 3.12 or later and [uv](https://docs.astral.sh/uv/). None of this needs the prices or a
network connection once the packages are installed.

```bash
git clone https://github.com/Vladosyna/kalshi-makers-takers-persistence
cd kalshi-makers-takers-persistence
uv sync
uv run pytest                                 # 529 tests
uv run python tools/verify_paper_figures.py   # the numbers in both papers
uv run python tools/make_paper_figures.py out # the figures of Paper A, into out/
```

Every push runs the tests, the linter and these checks in CI:

| Check | What it requires |
|---|---|
| [`verify_paper_figures.py`](tools/verify_paper_figures.py) | Paper A: every table cell and every number in the text follows from a result file or is on a list with a reason. Paper B: 35 figures |
| [`audit_source_quotes.py`](tools/audit_source_quotes.py) | Everything in quotation marks is a [recorded quotation](docs/source_quotes.yaml) |
| [`lint_tex.py`](tools/lint_tex.py) | The LaTeX is what the Markdown generates, and the journal version names neither the author nor this repository |
| [`build_paper_pdf.py --check-only`](tools/build_paper_pdf.py) | Every number in the Markdown stands in the PDFs as often |
| [`check_doc_links.py`](tools/check_doc_links.py) | Every relative link resolves against git's index, case included |
| [`test_r3_firewall.py`](tests/test_r3_firewall.py) | No code outside `r3/` imports it, so later data cannot reach the locked results |

They start from the result files and not from the text, because a reader who checks a paper by
hand looks for the source of each claim and misses the claim that has none. They cannot find a
result file that is itself wrong, which is how the withdrawn 41% got through.

## From the exchange to the papers

| Step | Command | What it gives |
|---|---|---|
| 1 | `kmt step-zero` | Checks that the public interface still serves what is needed, without an account. Stops if it does not ([last result](reports/step_zero/findings.md): GO) |
| 2 | `kmt fetch pass1` | All markets, their boundary prices and closing quotes |
| 3 | `kmt fetch pass2` | Every trade of the markets that pass the filters |
| 4 | `kmt build` | The filters, the count against the original, the frozen 2024 category mix |
| 5 | `kmt r1` | The replication: [`reports/r1/`](reports/r1/), for Paper B |
| 6 | `kmt r2`, `tools/run_event_study.py` | The first design for the later period, locked in August 2026: `verdict_lock.json`, `event_study.json` |
| 7 | `tools/run_decomposition_v2.py` | The mix, measured both ways: [`decomposition_v2`](reports/r2/decomposition_v2.md) |
| 8 | `tools/run_second_pass.py` | Clocks, recovered categories: [`second_pass`](reports/r2/second_pass.md) |
| 9 | `tools/run_third_pass.py` | The scheduled clock, quoted midpoints: [`third_pass`](reports/r2/third_pass.md) |
| 10 | `tools/run_fee_baseline.py` | The fee, with its baseline: [`fee_baseline`](reports/r2/fee_baseline.md) |
| 11 | `tools/reproduce_paper_a.py` | Recomputes from the cached prices what follows from them in Paper A, and prints the largest difference to the stored results |

Commands that begin with `kmt` run as `uv run kmt …`, the others as `uv run python tools/…`.

- **Steps 2 and 3 take weeks** at the rate in `config.yaml`, eight requests a second.
  Every fetch can be stopped and goes on where it was. Kalshi's Developer Agreement applies to
  whoever collects.
- **Use a second copy of the folder for steps 4 to 10.** They write over the stored results,
  including the locked ones.
- Steps 7 to 11 also need files made by smaller scripts. The full list of commands, in order, is
  in [`review_archive_readme.md`](tools/review_archive_readme.md), section "Collect the prices".
- Two passes are needed because the slope rests on a few prices per contract, while the returns
  of makers and takers need every trade. Pass 1 covers all markets, pass 2 only those that
  passed the filters.
- `kmt escalate`, `kmt report`, `kmt r3-check` and `kmt status` belong to the first design. They
  decide between a note and a paper, assemble the August draft, guard the locked results and show
  the last step-zero verdict.

What went wrong during collection, and how to restart it, is in
[`docs/operations.md`](docs/operations.md).

## How the analysis went

The order matters for how much weight the results can bear, so it is recorded in the
[plan](docs/analysis_plan.md) and in this repository's history.

| Date | What happened |
|---|---|
| 16&nbsp;July&nbsp;2026 | Plan committed: equations, thresholds and verdicts, before any estimate |
| 28&nbsp;July&nbsp;2026 | Addenda 1 to 4, before any estimate for the later period. The sourced fee schedule shows a surcharge per series, and the fee question moves to a difference-in-differences |
| 25&nbsp;August&nbsp;2026 | Collection finished, first results computed and locked |
| 29&nbsp;August&nbsp;2026 | First version of Paper A posted |
| 26&nbsp;December&nbsp;2026 | Its main result found to be wrong. Three passes under Addenda 7 to 9, each with its rules written down first. Addendum 10 corrects which fee estimate may be called an effect. **Analysis closed: no further specifications** |
| 1&nbsp;January&nbsp;2027 | Rewritten Paper A posted. Permission to share the prices requested from Kalshi |

The data are historical, so this is a commitment to a specification and not a pre-registration
blind to outcomes. The comparison of clocks was not planned in July. It began when the error
was found.

## Rules the code follows

- **Counts before estimates.** Sample sizes are compared with the original's first. Its standard
  errors are never used as a tolerance, because the two samples overlap.
  [`r1/reconcile.py`](src/kalshi_mt/r1/reconcile.py)
- **Measure the total before splitting it, and split it both ways.** A composition share is given
  only if both ways agree on its sign. [`r2/decomposition_v2.py`](src/kalshi_mt/r2/decomposition_v2.py)
- **A fee estimate keeps its baseline.** Without the prices from before the fee, a permanent
  difference between series counts as an effect. [`r2/did.py`](src/kalshi_mt/r2/did.py)
- **One definition of a return**, `(payout − price − fee) / price`. Subtracting the fee
  without dividing it by the price understates it about 20 times at 5 cents.
  [`fees/returns.py`](src/kalshi_mt/fees/returns.py)
- **Standard errors are clustered by event**, with a wild bootstrap below 50 events.
  [`r1/regression.py`](src/kalshi_mt/r1/regression.py)
- **Every count says whether it covers the YES side only or both sides.** The two are never compared.
- **Read-only.** No orders, no wallet, no account, public endpoints only, with a shared rate limit
  and backoff.

## Layout

```
src/kalshi_mt/      the package: fetch, store, r1, r2, r3, fees, control, report
tools/              analysis passes, checks on the papers, provenance of the inputs
tests/              no network needed
docs/
  analysis_plan.md              the plan and its ten dated addenda
  r1_reproduction_findings.md   the replication against the original's counts
  known_gaps.md                 what is missing from the data, and how far it matters
  operations.md                 running the collection: failures and restarts
  source_quotes.yaml            every quotation taken from the original paper
  sources/fees/                 the archived fee schedules
reports/
  r1/, r2/                      the result files
  final/                        both papers, figures, LaTeX, the SSRN sheet, self-assessments
data/                           fee schedule, category map, frozen mix (prices and trades stay out of git)
```

[`CLAUDE.md`](CLAUDE.md) is the engineering brief of July 2026 with its amendments.
[`kalshi-replication-spec.md`](kalshi-replication-spec.md) is its first draft, kept for history.
Where either differs from Paper A or the later addenda, the later text holds.

<details>
<summary><b>Scripts behind the inputs and single numbers</b></summary>

| Script | What it does |
|---|---|
| `fetch_fee_schedule_history.py` | Archives the Wayback captures of Kalshi's fee schedule and parses them into `version_history.json` |
| `fetch_series_fee_catalog.py` | Saves the fee type of every series from Kalshi's interface |
| `build_fees_yaml.py` | Generates `data/fees.yaml` from the two above. Do not edit the YAML by hand |
| `fetch_market_timing.py`, `fetch_open_quotes.py` | Time fields of every contract; bid and ask a day after opening for 10,000 contracts |
| `measure_r1_sample.py` | What each filter removes, the size of the tape, prices by lookback day against the original's tables |
| `measure_maker_fee_treatment.py` | Share of markets and volume under the maker fee, by month |
| `measure_fee_model_impact.py` | Returns under the original's fee model and under the published schedule |
| `measure_mismatch_filter.py` | Four readings of the original's 63-contract filter |
| `measure_backfill_hypothesis.py`, `diagnose_r1_gap.py` | Why the sample differs from the original's |
| `measure_endpoint_families.py` | Which endpoint answers for a market of a given age, and how many markets have no quotes |
| `measure_polymarket_categories.py` | How many Polymarket questions the category map covers |
| `check_panel_determinism.py` | Builds the replication sample twice and compares |
| `r2_readiness.py`, `r2_identification_check.py`, `measure_tail_yield.py` | State of the collection, used while it ran |
| `paper_tex.py`, `build_paper_pdf.py`, `make_paper_figures.py` | LaTeX, both PDFs and the figures of Paper A, from its Markdown and the result files |
| `build_review_archive.py` | An anonymous copy of code and results for the journal's reviewers, without the prices |

</details>

## Citing

For the findings, cite Paper A:

> Yurchyna, V. (2027). *Which Price, Which Mix? Measuring the Favorite–Longshot Bias in a Growing
> Prediction Market: Evidence from Kalshi, 2021–2026.* Working paper, SSRN 7364100.

For the code and the result files, cite this repository ([`CITATION.cff`](CITATION.cff)). The
replicated study is a working paper as far as we know. Check its status before citing it as
published.

## License

- **Code and result files:** [MIT](LICENSE).
- **The papers**, everything in `reports/final/`: [CC BY-NC-ND 4.0](reports/final/LICENSE.md), as on SSRN.
- **The market data and the archived fee schedules** belong to Kalshi and are covered by neither.
