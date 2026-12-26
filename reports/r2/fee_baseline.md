# The fee estimate, with its baseline

Specification: [`docs/analysis_plan.md`](../../docs/analysis_plan.md), Addendum 10, pushed (125eefb) before the three new
fits. A correction of a mislabeled estimator, not a new pass. Full output: [`fee_baseline.json`](fee_baseline.json).
`verdict_lock.json` is unchanged.

δ is the change in the slope ψ of (Y−P) on P while a series is charged a maker fee; δ_E is the difference in slope between
charged and never-charged series while the charged ones are not being charged. Brackets are 95% intervals. Last trades,
repaired series.

## Result

**The clean-controls fit is not a difference-in-differences.** It drops every price a charged series has while it is not
charged, and the baseline with it. What it returns is δ_E + δ, near enough: the slope of charged series minus the slope of
never-charged ones in the same months.

**With the baseline kept, the interval includes zero on all four clocks.** The rule of Addendum 10 for claiming an effect is
not met. The design does not show whether the fee changed the slope.

| Clock | δ, difference-in-differences | SE | δ_E (SE) | Within-month contrast |
|---|---|---|---|---|
| Standard sample (all prices) | **+0.0145 [−0.0106, +0.0397]** | 0.0128 | −0.0127 (0.0115) | +0.0020 [−0.0103, +0.0143] |
| Without lookback day 0 | **+0.0293 [−0.0069, +0.0655]** | 0.0185 | −0.0138 (0.0157) | +0.0155 [−0.0050, +0.0361] |
| 24h after open | **+0.0139 [−0.0459, +0.0737]** | 0.0305 | −0.0058 (0.0287) | +0.0075 [−0.0138, +0.0289] |
| S1, 24h before scheduled end, still open | **+0.0037 [−0.0339, +0.0413]** | 0.0192 | +0.0214 (0.0164) | +0.0244 [+0.0037, +0.0451] |

- **The precise zero was two numbers that cancel.** On all prices δ_E is −0.0127 and δ is +0.0145. Neither is
  distinguishable from zero on its own.
- **The one contrast that excluded zero was mostly baseline.** On S1 the contrast is +0.0244. Of that, δ_E is +0.0214 and δ is
  +0.0037. So by the point estimates rule 4 of Addendum 9 failed on a gap between the two groups of series more than on the
  fee. Here too neither part is distinguishable from zero on its own.
- **The intervals are wide.** Half-widths run from 0.025 to 0.060, against a slope of +0.025 on the standard sample before
  May 2025. All four intervals include a rise of that size. Those at 24h after open and on S1 also include a fall of that size.

| Clock | Charged prices | Never charged | Baseline | Charged series | Events |
|---|---|---|---|---|---|
| Standard sample (all prices) | 148,646 | 1,156,051 | 25,748 | 98 | 119,646 |
| Without lookback day 0 | 118,099 | 766,673 | 21,027 | 98 | 83,902 |
| 24h after open | 20,016 | 251,805 | 2,246 | 76 | 83,022 |
| S1, 24h before scheduled end, still open | 24,097 | 219,480 | 3,795 | 82 | 80,031 |

Every fit has 60 calendar months except S1, which has 57. The control rows of the regression are the never-charged and
the baseline prices together.

## Is the charged group the same before and after?

**Partly.** On all prices 42 of the 98 charged series have any price before their first charge. Those 42 supply 89% of the
charged prices, so the other 56 matter little by weight. But the 42 do not weigh the same on the two sides: the distribution
of baseline prices over series and that of charged prices overlap by 53%.

| Clock | Charged series | With prices before the first charge | Their share of charged prices | Overlap of the two distributions |
|---|---|---|---|---|
| Standard sample (all prices) | 98 | 42 | 89.1% | 53% |
| Without lookback day 0 | 98 | 42 | 87.7% | 52% |
| 24h after open | 76 | 35 | 96.6% | 59% |
| S1, 24h before scheduled end, still open | 82 | 35 | 94.5% | 55% |

The overlap is 100% if every series has the same share of the baseline as of the charged prices and 0% if no series has both.
It was added to Addendum 10's two numbers after they were computed; it describes and carries no rule.

The largest series on each side, all prices:

| Series | Baseline prices | Share of baseline | Charged prices | Share of charged |
|---|---|---|---|---|
| KXPGATOUR | 4,650 | 18.1% | 18,723 | 12.6% |
| KXCPI | 2,710 | 10.5% | 1,144 | 0.8% |
| KXNCAAFGAME | 2,050 | 8.0% | 14,463 | 9.7% |
| KXU3 | 1,973 | 7.7% | 1,067 | 0.7% |
| KXPAYROLLS | 1,480 | 5.7% | 1,578 | 1.1% |
| KXNFLSPREAD | 496 | 1.9% | 12,646 | 8.5% |
| KXEPLGAME | 712 | 2.8% | 10,599 | 7.1% |
| KXNFLTOTAL | 529 | 2.1% | 9,226 | 6.2% |

Four series on economic releases (KXCPI, KXCPIYOY, KXU3, KXPAYROLLS) are 30% of the baseline and 4% of the charged
prices. One δ_E stands for all of them, so this change of mix among the charged series is inside δ. All baseline prices come from
before the first charge: no series in the panel has prices after leaving the list.

## What the printed lists reached

The paper quotes these shares and no result file held them. Markets that pass the volume and duration filters, by closing date.

| Closed | Lists in force | Markets | Charged, share of markets | Share of volume |
|---|---|---|---|---|
| 13 May – 4 June 2025 | 29 series | 2,669 | 8.1% | 40.5% |
| 13 May – 7 July 2025 | 29, then 39 | 7,108 | 8.0% | 61.0% |
| 13 May – 17 September 2025 | 29, 39, 48, 101, 111 | 18,860 | 14.4% | 66.2% |

The 8.0% and 61% that Addendum 2 calls the "first list era" cover the first **two** lists. Under the first alone the share of volume
is 40.5%. For 17 September itself the schedule used here holds the 103 series of its lower bound, not
the 111 printed that day (`docs/known_gaps.md`).

## Checks

- The all-prices fit returns the second pass's value: largest difference 2e-13.
- `tests/test_r2_did.py` plants a permanent difference and no fee effect. The full regression finds zero; the clean-controls fit
  returns the permanent difference.
- Reproduce: `python tools/run_fee_baseline.py`, after `run_second_pass.py` and `run_third_pass.py`.
