# Composition decomposition, recomputed

Specification: [`docs/analysis_plan.md`](../../docs/analysis_plan.md), Addendum 7. Post hoc: the
published result was already known to be wrong. The specification and the reporting rule were committed
before any number below was computed. Full output: [`decomposition_v2.json`](decomposition_v2.json).

**Read with [`second_pass.md`](second_pass.md)** (note of 2026-12-26). It repairs the missing series, and shows that the
sign of ψ depends on when the price is taken in both periods, which limits what results 3 and 4 below can support.

ψ is the Mincer–Zarnowitz slope of (Y−P) on P. Positive means favorite–longshot bias, negative means the
reverse. PRE is 2021-01 → 2025-04, POST is 2025-05 → 2026-06. Brackets are 95% event-bootstrap intervals
(999 draws, seed 20261226).

## Result

1. **The bias fell; the published total said it rose.** The pooled slope went from
   +0.0254 to +0.0017: **A = −0.0237 [−0.0362, −0.0104]**, against a published "aggregate" of
   +0.0677. A is negative with an interval excluding zero in all six specifications.
2. **No percentage can be quoted. The composition share is not identified.** Rule D needs an interval for
   A that excludes zero, which holds, and C1 and C2 of the same sign, which fails: C1 = −0.0201,
   C2 = +0.0246. It fails in every specification. "41%" has no replacement.
3. **The sign of the composition effect depends on which period's behaviour it is priced at**, and the
   reason is Sports. It went from 4.3% to 51.0% of rows
   while its own slope went from +0.074 to +0.002. At
   PRE slopes, adding Sports raises ψ; at POST slopes it lowers it.
4. **Closing prices hide a reversed bias in POST.** Without lookback day 0 the POST slope is
   −0.0242 [−0.0298, −0.0185]; at 24 hours before close it is
   −0.0373 [−0.0427, −0.0320]. The near-zero POST slope in the full panel mixes rows that
   point in opposite directions. On day 0 alone the slope went from +0.031 to
   +0.025; on days 1–10, from +0.021 to −0.024.
   Nearly all of the fall is in prices from before the last day. (This day-0 split was added after E4a and
   is not in Addendum 7.)

## Primary specification

124,732 PRE rows (10,061 events), 1,205,713 POST rows
(109,622 events).

| Quantity | Estimate | 95% interval |
|---|---|---|
| **A**, the total | −0.0237 | [−0.0362, −0.0104] |
| A on common categories | −0.0201 | [−0.0325, −0.0068] |
| E_post, categories only in POST | −0.0036 | [−0.0046, −0.0026] |
| **C1**, composition, at POST behaviour | −0.0201 | [−0.0270, −0.0128] |
| **W1**, within, at the PRE mix | +0.0000 | [−0.0152, +0.0142] |
| **C2**, composition, at PRE behaviour | +0.0246 | [+0.0043, +0.0458] |
| **W2**, within, at the POST mix | −0.0447 | [−0.0670, −0.0231] |
| **C midpoint** | +0.0022 | [−0.0087, +0.0133] |
| **W midpoint** | −0.0224 | [−0.0367, −0.0077] |

C1 + W1 = C2 + W2 = A on common categories, exactly; adding E_post gives A. There is no PRE-only category.
The analytic event-clustered interval for A is [−0.0358, −0.0117].

The two orderings tell opposite stories. With the PRE mix held fixed, the slope did not change at all
(W1 = +0.0000) and the whole fall is composition. With the POST mix held fixed, the within term is more
than the whole fall (W2 = −0.0447) and composition pushed the other way. The midpoint puts composition at
about zero and the fall within categories, but it averages two disagreeing answers, so it is not a finding.

"Within" is not pure behaviour. Only category shares are held fixed, so it also contains changes in the
price distribution, horizon mix and series inside each category. And A compares two whole periods: it is
not the effect of the maker fee.

### Categories with at least 1% of rows in either period

| Category | Share PRE | Share POST | ψ PRE | ψ POST | Events PRE / POST |
|---|---|---|---|---|---|
| Sports | 4.3% | 51.0% | +0.074 | +0.002 | 354 / 67,900 |
| (unmapped) | 0.0% | 12.9% | — | −0.012 | 0 / 22,506 |
| Mentions | 1.9% | 8.7% | +0.033 | +0.022 | 37 / 1,672 |
| Entertainment | 17.0% | 7.8% | +0.011 | −0.001 | 1,005 / 2,886 |
| Climate and Weather | 23.5% | 7.0% | +0.024 | +0.029 | 4,673 / 7,947 |
| Politics | 12.7% | 3.0% | +0.027 | +0.046 | 721 / 1,159 |
| Economics | 18.5% | 2.5% | +0.026 | +0.026 | 959 / 650 |
| Elections | 0.7% | 2.1% | +0.041 | +0.020 | 53 / 728 |
| Commodities | 0.4% | 1.2% | −0.075 | +0.012 | 82 / 369 |
| Crypto | 0.5% | 1.1% | +0.118 | −0.005 | 48 / 574 |
| Financials | 16.3% | 1.0% | +0.020 | +0.054 | 1,388 / 500 |
| Science and Technology | 1.4% | 0.8% | +0.037 | +0.074 | 73 / 240 |
| Health | 1.8% | 0.0% | +0.026 | +0.063 | 405 / 19 |

## Sensitivities

| Specification | Rows PRE / POST | A | C1 | W1 | C2 | W2 | C midpoint | W midpoint | % allowed |
|---|---|---|---|---|---|---|---|---|---|
| **Primary** | 124,732 / 1,205,713 | −0.0237 [−0.0362, −0.0104] | −0.0201 | +0.0000 | +0.0246 | −0.0447 | +0.0022 [−0.0087, +0.0133] | −0.0224 [−0.0367, −0.0077] | no |
| E1. PRE is calendar 2024 | 39,090 / 1,205,713 | −0.0369 [−0.0534, −0.0208] | −0.0168 | −0.0141 | +0.0142 | −0.0451 | withdrawn | withdrawn | no |
| E2. Categories under 50 events dropped | 118,384 / 921,932 | −0.0159 [−0.0277, −0.0026] | −0.0175 | +0.0016 | +0.0297 | −0.0456 | +0.0061 [−0.0057, +0.0178] | −0.0220 [−0.0376, −0.0071] | no |
| E3. Unmapped markets mapped | 124,732 / 1,205,713 | −0.0237 [−0.0362, −0.0104] | −0.0184 | −0.0022 | +0.0249 | −0.0455 | +0.0033 [−0.0086, +0.0151] | −0.0238 [−0.0392, −0.0092] | no |
| E4a. Without lookback day 0 | 91,510 / 814,289 | −0.0457 [−0.0630, −0.0276] | −0.0402 | +0.0026 | +0.0343 | −0.0718 | −0.0030 [−0.0194, +0.0124] | −0.0346 [−0.0545, −0.0116] | no |
| E4b. One price, 24h before close | 27,721 / 266,479 | −0.0481 [−0.0615, −0.0348] | −0.0454 | +0.0186 | +0.0165 | −0.0434 | −0.0145 [−0.0324, +0.0020] | −0.0124 [−0.0339, +0.0105] | no |

- **E1: ignore C2 and W2.** Calendar 2024 has 2 Sports rows from
  1 event, and the POST mix gives them more than half the weight. Only A and W1 are usable, so rule D says nothing here.
  *Corrected 2026-12-26:* that event is absent from 37% of bootstrap draws, which changes the set of common categories, so the
  E1 intervals for ψ_POST(common), E_post, A_common, C1, C2, W2 and both midpoints are withdrawn (Addendum 8).
- **E2** drops (unmapped), Companies, Crypto, Education, Exotics, Health, Mentions, Social, Transportation, World.
- **E4b** keeps 294,200 contracts; the rest had no trade by 24 hours before close, and
  more of them are missing in POST than in PRE. The PRE slope there is +0.0108 [−0.0009, +0.0226]:
  at that horizon the PRE bias itself is not distinguishable from zero. Neither midpoint excludes zero, so
  the primary specification's "the fall is within categories" does not carry over.

## Sports slope

ψ with its event-clustered standard error.

| Prices | PRE | 1 May – 7 Sep 2025 | from 8 Sep 2025 | May – Sep 2025 | from Oct 2025 |
|---|---|---|---|---|---|
| Full panel | +0.074 (0.017) | +0.013 (0.009) | +0.002 (0.002) | +0.020 (0.008) | +0.001 (0.002) |
| Without day 0 | +0.104 (0.027) | +0.006 (0.016) | −0.043 (0.005) | +0.017 (0.015) | −0.045 (0.005) |
| 24h before close | +0.056 (0.028) | −0.035 (0.016) | −0.035 (0.004) | −0.015 (0.015) | −0.036 (0.005) |

In PRE, Sports shows the ordinary bias, on only 354 events. From 8 September 2025 it is zero with day 0
(+0.002) and clearly reversed without it (−0.043) or
at 24 hours before close (−0.035). For May to September the sign depends on the
price used. This is consistent with stale closing prices; it does not show that day-0 trades came after the
result was known, which was not tested.

## What the unmapped 15.2% is

Ordinary markets whose event metadata was never fetched. All 59,369 contracts
(12.9% of POST rows) lack both the category and the series ticker; none are in PRE,
and 57,062 closed in May or June 2026. The series can be read off the event ticker, and every one is in Kalshi's own
catalog, so none stay unmapped. 26,256 are multi-event combination markets (`KXMVE…`), which Kalshi files
under Exotics.

| Kalshi category | Contracts | Rows |
|---|---|---|
| Exotics | 26,266 | 45,469 |
| Sports | 25,316 | 75,629 |
| Mentions | 3,311 | 10,489 |
| Commodities | 1,098 | 3,547 |
| Entertainment | 1,045 | 7,342 |
| Elections | 617 | 4,779 |
| Crypto | 552 | 1,263 |
| Financials | 515 | 1,263 |
| Politics | 282 | 2,099 |
| Economics | 166 | 1,506 |
| Climate and Weather | 104 | 836 |
| Science and Technology | 97 | 719 |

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
