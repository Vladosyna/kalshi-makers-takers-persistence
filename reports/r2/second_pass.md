# Second pass: the missing series, the price clock, and what may be said

Specification: [`docs/analysis_plan.md`](../../docs/analysis_plan.md), Addendum 8 and its note of 2026-12-26, both
pushed before parts A to C were computed. Post hoc: the Addendum 7 results were known. Full output:
[`second_pass.json`](second_pass.json). `verdict_lock.json`, the paper, the README and the SSRN text are unchanged.

**Corrected 2026-12-26**, after this report was first pushed (fb0c8da). No number changed. Three statements did: what the
slope on contracts that did not close early shows (Result, B2), what a price before the scheduled start could do for this
study (B3, Shah), and the event-study test, which is now in Result as well as in part A.

**Corrected 2026-12-26 (Addendum 10).** The clean-controls fit is called a difference-in-differences nowhere below any more. It has no
baseline: it compares charged and never-charged series within the same months. The difference-in-differences is the two-way
fixed-effects fit, now on four clocks in [`fee_baseline.md`](fee_baseline.md). No number here changed.

**Superseded in part by [`third_pass.md`](third_pass.md).** Two statements below no longer hold: that the fee result stands on every
clock, and that ψ is lower in POST than in PRE on every clock. The negative POST slope at B1 turns out to be noise in last trades.

ψ is the slope of (Y−P) on P: positive means favorite–longshot bias. PRE is up to April 2025, POST is May 2025 to
June 2026. Brackets are 95% intervals.

## Result

**The within-month fee contrast stays near zero.** It is not an estimate of the fee's effect (see the correction above). With the lost series repaired, the clean-controls value is **+0.0020 [−0.0103, +0.0143]**, against
−0.0016 [−0.0141, +0.0109] before. It is also indistinguishable from zero without day 0 (+0.0155 [−0.0050, +0.0361]) and at 24 hours after
open (+0.0075 [−0.0138, +0.0289]). The same repair moves the event study's joint post-treatment test the other way, from
p = 0.021 to p = 0.0065. That test compares every month with month −1 alone; what it means is taken up in
[Addendum 9](../../docs/analysis_plan.md), part C.

**"The bias persisted in the mix studied before May 2025" may not be written.** It fails at B1, the one check that was
still open. At 24 hours after open there is no favorite–longshot bias to persist: ψ_PRE is −0.0278 [−0.0433, −0.0140]. The
fixed-mix level, +0.023 to +0.029 when prices are counted from the close, is −0.0143 [−0.0335, +0.0024] on this clock and
−0.0363 [−0.0761, −0.0043] at 72 hours.

**The sign of ψ depends on when the price is taken, in both periods.** On the same contracts, a day after open and at the
last trade, it is −0.028 and +0.030 in PRE, and
−0.052 and +0.024 in POST. So "the bias reversed" is
allowed by the letter of rule 2 (pooled POST and both Sports windows are negative at B1), but PRE passes the same test. It
describes the clock, not a change in May 2025, and I would not write it as one.

**Early closing does not explain the negative slopes, and the evidence for that is B1.** Its clock ignores the close, and the
slope is negative there too. *Corrected:* this paragraph used to rest on the slope of contracts that did not close early,
−0.0378 [−0.0452, −0.0304] in POST. That is not evidence, because Addendum 8 itself says that set is selected on the
outcome. Only 346 POST contracts could not close early, so the clean set cannot decide it either.

**The repair changes one locked verdict.** δ̄_publication goes from −0.0311 [−0.0637, +0.0014] (indeterminate) to
−0.0351 [−0.0694, −0.0008] (**vanished**). See part A: by the letter of §5 this triggers escalation, and it is fragile.

**What holds on every clock:** ψ is lower in POST than in PRE. A is negative with an interval excluding zero in all six
Addendum 7 specifications and in both versions of B1 (−0.0245 [−0.0393, −0.0083] at 24 hours). At B1, though, most of that comes from
categories that exist only in POST; on common categories it is −0.0050 [−0.0198, +0.0108].

| Statement | May it be written? | Why |
|---|---|---|
| "The bias persisted in the mix studied before May 2025" | **No** | Passes in the primary specification and E3, fails at B1: the W1 interval includes −ψ_PRE |
| "The bias reversed" (POST; Sports May–Sep 2025; Sports from Sep 2025) | By the letter, yes | ψ < 0 at B1 with intervals excluding zero. But the same is true of PRE, so not as a change over time |
| "No effect of the maker fee on the slope is detected" | **Withdrawn** | Was "Yes", from the within-month contrast, which has no baseline. See [`fee_baseline.md`](fee_baseline.md) |
| "The market as a whole is unbiased" | **No** | ψ_POST near zero adds a positive day 0 to negative days 1–10 |
| Any composition percentage | **No** | Rule D, Addendum 7 |

## A. The missing series

### Fee: the two fits

The first row is the difference-in-differences. The second is the within-month contrast, without a baseline.

| Fit | Stored | Repaired | Treated rows | Control rows | Treated series |
|---|---|---|---|---|---|
| Two-way fixed effects | +0.0113 [−0.0139, +0.0365] | +0.0145 [−0.0106, +0.0397] | 141,708 → 148,646 | 1,188,737 → 1,181,799 | 98 → 98 |
| **Clean controls** | −0.0016 [−0.0141, +0.0109] | +0.0020 [−0.0103, +0.0143] | 141,708 → 148,646 | 1,162,989 → 1,156,051 | 98 → 98 |

### Event study

| Joint test | Stored | Repaired |
|---|---|---|
| Pre-treatment, jointly zero | χ²(5) = 3.24, p = 0.663 | χ²(5) = 3.24, p = 0.663 |
| Post-treatment, jointly zero | χ²(10) = 21.01, p = 0.021 | χ²(10) = 24.46, p = 0.006 |

The parallel-trends check is untouched. The post-treatment test gets stronger, p = 0.021 → 0.0065, with
the same shape (months 3 and 4); only the month 9+ coefficient moves. It remains exploratory, as Addendum 6 says. Coefficients are in the appendix.

### Maker margin at prices ≥50c

| Layer | Stored | Repaired |
|---|---|---|
| Gross | +2.4008% | +2.4008% |
| Net of own-era fees | +4.3853% | +4.3703% |
| Pre-2025 schedule held constant | +4.5444% | +4.5444% |

Charged maker sides go from 60,027,135 to 65,098,867. Only the net layer moves, by
−0.015 percentage points, and the ribbon still never crosses zero (appendix).

### Locked verdicts

| | Stored | Repaired |
|---|---|---|
| δ̄_fee | +0.0399 [+0.0071, +0.0726], indeterminate | +0.0399 [+0.0071, +0.0726], indeterminate |
| δ̄_publication | −0.0311 [−0.0637, +0.0014], indeterminate | −0.0351 [−0.0694, −0.0008], vanished |

**The publication verdict flips from "indeterminate" to "vanished"** because the upper end of the interval
moves from +0.0014 to −0.0008. Three things to weigh before using it:

- By §5 as written, δ̄_pub rejecting zero **triggers the escalation rule**. I did not redetermine escalation; that is
  your decision.
- It fails the plan's own horizon check (§2.6): the sign is positive at lookback days 2, 3, 4.
- It is counted from the close, and part B shows what that clock does to ψ.

## B1. A clock fixed in advance

One price per contract, at a set time after open. The middle column is B1 in the reading rules.

| Quantity | Addendum 7 primary | **24h after open** | 72h after open |
|---|---|---|---|
| ψ_PRE | +0.0254 [+0.0125, +0.0369] | −0.0278 [−0.0433, −0.0140] | −0.0103 [−0.0360, +0.0137] |
| ψ_POST | +0.0017 [−0.0013, +0.0044] | −0.0523 [−0.0582, −0.0470] | −0.0481 [−0.0557, −0.0408] |
| A | −0.0237 [−0.0362, −0.0104] | −0.0245 [−0.0393, −0.0083] | −0.0378 [−0.0642, −0.0107] |
| A, common categories | −0.0201 [−0.0325, −0.0068] | −0.0050 [−0.0198, +0.0108] | −0.0256 [−0.0520, +0.0018] |
| E_post, categories only in POST | −0.0036 [−0.0046, −0.0026] | −0.0195 [−0.0209, −0.0181] | −0.0122 [−0.0140, −0.0105] |
| C1 | −0.0201 [−0.0270, −0.0128] | −0.0185 [−0.0354, +0.0002] | +0.0004 [−0.0293, +0.0373] |
| W1 | +0.0000 [−0.0152, +0.0142] | +0.0135 [−0.0113, +0.0361] | −0.0260 [−0.0738, +0.0157] |
| C2 | +0.0246 [+0.0043, +0.0458] | +0.0272 [−0.0160, +0.0697] | +0.0229 [−0.0240, +0.0705] |
| W2 | −0.0447 [−0.0670, −0.0231] | −0.0321 [−0.0754, +0.0139] | −0.0485 [−0.0956, +0.0035] |
| C midpoint | +0.0022 [−0.0087, +0.0133] | +0.0043 [−0.0200, +0.0280] | +0.0116 [−0.0159, +0.0424] |
| W midpoint | −0.0224 [−0.0367, −0.0077] | −0.0093 [−0.0364, +0.0177] | −0.0373 [−0.0746, +0.0015] |

Sports:

| Prices | PRE | 1 May – 7 Sep 2025 | from 8 Sep 2025 |
|---|---|---|---|
| Full panel (Addendum 7) | +0.074 [+0.041, +0.107] | +0.013 [−0.005, +0.031] | +0.002 [−0.002, +0.005] |
| **24h after open** | +0.039 [−0.029, +0.106] | −0.057 [−0.100, −0.013] | −0.047 [−0.055, −0.039] |
| 72h after open | +0.070 [+0.007, +0.133] | −0.034 [−0.080, +0.013] | −0.038 [−0.048, −0.027] |

Sports in PRE at 24 hours rests on 810 contracts in 314 events and is not distinguishable from zero.

**Same contracts, different moments** (added after B1, not in Addendum 8). B1 changes the clock and also drops contracts
that had not traded yet. Holding the contracts fixed shows that the clock does it. The first and last rows cover identical
contracts; the middle ones cover those with a price at that moment. For a contract open less than 48 hours, "24h before
close" comes earlier than "24h after open".

| Price taken at | ψ PRE | ψ POST |
|---|---|---|
| 24h after open | −0.0278 [−0.0430, −0.0126] | −0.0523 [−0.0577, −0.0468] |
| 24h before close | +0.0084 [−0.0061, +0.0229] | −0.0427 [−0.0490, −0.0363] |
| Lookback days 1–10 | +0.0219 [−0.0014, +0.0452] | −0.0309 [−0.0379, −0.0238] |
| Day 0, last trade | +0.0299 [+0.0270, +0.0327] | +0.0240 [+0.0235, +0.0245] |

**What B1 cannot tell apart.** A price a day after open can be thin or stale. Noise in P alone pushes ψ below zero, because P
appears on both sides of the regression. A negative ψ at B1 may therefore be noise in early prices rather than
overpriced favorites. This was not tested, and it is a reason not to build a headline on B1 either.

**Who is in the sample.** Contracts, with the YES rate in brackets:

| Clock and period | In scope | Used | Closed too soon | No trade yet |
|---|---|---|---|---|
| 24h, PRE | 33,222 | 26,444 (26.9%) | 0 (—) | 6,778 (25.8%) |
| 24h, POST | 391,424 | 247,623 (38.6%) | 0 (—) | 143,801 (37.5%) |
| 72h, PRE | 33,222 | 9,479 (29.6%) | 20,629 (24.7%) | 3,114 (30.3%) |
| 72h, POST | 391,424 | 116,770 (36.0%) | 218,257 (40.6%) | 56,397 (33.2%) |

## B2. Early closing

Metadata for 424,565 of
424,646 contracts, so no sample was needed. "Closed early" means more than 24
hours before `expected_expiration_time`.

| Group | Contracts | Can close early | Closed early | YES rate, closed early | YES rate, rest |
|---|---|---|---|---|---|
| PRE | 33,222 | 95.6% | 8.4% | 42.9% | 25.1% |
| POST | 391,424 | 99.9% | 12.1% | 31.1% | 39.1% |
| Sports PRE | 1,177 | 100.0% | 5.2% | 24.6% | 33.2% |
| Sports POST | 255,286 | 100.0% | 7.4% | 17.2% | 42.5% |

Nearly every contract **can** close early, so the flag separates nothing. In POST, those that did close early resolved YES
less often than the rest, the opposite of the suspected mechanism. In PRE they resolved YES more often, as suspected.

| Group | Contracts that… | Contracts | ψ with day 0 | ψ without day 0 |
|---|---|---|---|---|
| PRE | (i) could not close early | 1,451 | +0.0396 [+0.0080, +0.0712] | +0.0376 [−0.0098, +0.0849] |
| PRE | (ii) (i) plus did not close early | 30,351 | +0.0173 [+0.0067, +0.0280] | +0.0097 [−0.0063, +0.0257] |
| PRE | closed early | 2,800 | +0.0350 [−0.0024, +0.0723] | +0.0337 [−0.0125, +0.0799] |
| POST | (i) could not close early | 346 | −0.0896 [−0.2035, +0.0242] | −0.1353 [−0.2885, +0.0180] |
| POST | (ii) (i) plus did not close early | 344,153 | −0.0002 [−0.0031, +0.0027] | −0.0378 [−0.0452, −0.0304] |
| POST | closed early | 47,272 | +0.0075 [−0.0001, +0.0151] | +0.0014 [−0.0087, +0.0115] |
| Sports PRE | (i) could not close early | 0 | — | — |
| Sports PRE | (ii) (i) plus did not close early | 1,116 | +0.0728 [+0.0382, +0.1075] | +0.1027 [+0.0455, +0.1598] |
| Sports PRE | closed early | 61 | +0.0712 [−0.0659, +0.2083] | +0.0831 [−0.1002, +0.2664] |
| Sports POST | (i) could not close early | 0 | — | — |
| Sports POST | (ii) (i) plus did not close early | 236,345 | +0.0018 [−0.0013, +0.0049] | −0.0512 [−0.0618, −0.0405] |
| Sports POST | closed early | 18,941 | −0.0265 [−0.0438, −0.0091] | −0.0371 [−0.0594, −0.0148] |

Set (i) is the only one free of selection on the outcome, and it is too small to decide anything
(346 contracts in POST, none in Sports).

**The fields are not overwritten.** Of the contracts that closed at an odd second, which means an event closed them,
`expected_expiration_time` equals the close in 0.1%. Kalshi's documentation confirms the premise: `close_time` "may be moved
earlier if `can_close_early` is true".

## B3. Day-0 trades after the event

**Not answerable from this field.** `occurrence_datetime` exists only for contracts closing in 2026 (142,659, or
36.4% of POST). It equals the expected expiration in 73% of them, and
92% in Sports. Shah finds it exactly 180 minutes after the scheduled start in 600 of 600
MLB markets. It is a scheduled time, not the moment the outcome was known, and it looks like a scheduled end rather than a
start: the median market closes 28 minutes before it. For the record, 15.5%
of day-0 prices were traded after it (16.9% in Sports).

## Day 0: how much is mechanical

If the outcome is known and the price stands at 1c or 99c, ψ = +0.0204 with no bias at all.

| Period | Prices | ≤2c or ≥98c | Of those, agree with the outcome | ψ, all | ψ, extreme prices | ψ, 5–95c |
|---|---|---|---|---|---|---|
| PRE | 33,222 | 76.0% | 99.87% | +0.0311 [+0.0281, +0.0340] | +0.0197 [+0.0184, +0.0210] | +0.1226 [+0.1014, +0.1438] |
| POST | 391,424 | 87.9% | 99.95% | +0.0251 [+0.0247, +0.0255] | +0.0201 [+0.0199, +0.0203] | +0.1107 [+0.1015, +0.1199] |

**Partly, by the rule fixed in advance.** The extreme prices give +0.0201, the mechanical value, and in POST
87.8% of day-0 prices are extreme and already right, close to the
90% estimate. But prices of 5–95c have a large positive slope of their own, so the mechanics do not explain all of
+0.0251. Whether that remainder is bias is not settled here: a last trade is itself selected, because
trading stops at different moments in markets heading to YES and to NO.

## C. The fee result on other clocks

Clean controls, repaired series.

| Prices | δ | Treated rows | Control rows | Treated series |
|---|---|---|---|---|
| Part A, all prices | +0.0020 [−0.0103, +0.0143] | 148,646 | 1,156,051 | 98 |
| Without lookback day 0 | +0.0155 [−0.0050, +0.0361] | 118,099 | 766,673 | 98 |
| 24h after open | +0.0075 [−0.0138, +0.0289] | 20,016 | 251,805 | 76 |

## D. The fixed-mix result

W1 is the change in ψ at the PRE mix; the level is ψ_POST at the PRE mix.

| Specification | ψ_PRE | W1 | Level, ψ_POST at the PRE mix | W1 contains 0 | W1 excludes −ψ_PRE |
|---|---|---|---|---|---|
| Primary | +0.0254 [+0.0125, +0.0369] | +0.0000 [−0.0152, +0.0142] | +0.0255 [+0.0172, +0.0329] | yes | yes |
| E1, PRE is 2024 | +0.0386 [+0.0215, +0.0542] | −0.0141 [−0.0320, +0.0038] | +0.0245 [+0.0155, +0.0321] | yes | yes |
| E2, thin categories dropped | +0.0238 [+0.0107, +0.0349] | +0.0016 [−0.0131, +0.0170] | +0.0253 [+0.0163, +0.0330] | yes | yes |
| E3, unmapped mapped | +0.0254 [+0.0125, +0.0369] | −0.0022 [−0.0189, +0.0121] | +0.0232 [+0.0116, +0.0327] | yes | yes |
| E4a, without day 0 | +0.0214 [+0.0039, +0.0373] | +0.0026 [−0.0159, +0.0237] | +0.0241 [+0.0134, +0.0343] | yes | yes |
| E4b, 24h before close | +0.0108 [−0.0009, +0.0226] | +0.0186 [+0.0038, +0.0322] | +0.0294 [+0.0214, +0.0373] | no | yes |
| **B1, 24h after open** | −0.0278 [−0.0433, −0.0140] | +0.0135 [−0.0113, +0.0361] | −0.0143 [−0.0335, +0.0024] | yes | no |
| B1, 72h after open | −0.0103 [−0.0360, +0.0137] | −0.0260 [−0.0738, +0.0157] | −0.0363 [−0.0761, −0.0043] | yes | no |

Counted from the close, the level stays between +0.023 and +0.029 whichever price is used. That stability does not survive a
clock that starts at the open. In E4b, W1 is positive with an interval excluding zero: there ψ at the PRE mix rose.

The E1 intervals for ψ_POST(common), E_post, A_common, C1, C2, W2 and both midpoints are withdrawn (Addendum 8 note, item 4).

## Six large categories (descriptive)

ψ PRE → POST; change with interval. Eighteen comparisons, no correction.

| Category | Primary | E4a, without day 0 | B1, 24h after open |
|---|---|---|---|
| Sports | +0.074 → +0.002; −0.072 [−0.106, −0.039] | +0.104 → −0.040; −0.143 [−0.196, −0.090] | +0.039 → −0.047; −0.086 [−0.150, −0.017] |
| Entertainment | +0.011 → −0.001; −0.012 [−0.041, +0.019] | +0.006 → −0.006; −0.012 [−0.048, +0.023] | −0.069 → −0.075; −0.006 [−0.057, +0.039] |
| Climate and Weather | +0.024 → +0.029; +0.005 [−0.005, +0.015] | +0.016 → +0.039; +0.023 [−0.010, +0.061] | −0.060 → +0.003; +0.063 [+0.039, +0.089] |
| Politics | +0.027 → +0.046; +0.019 [−0.042, +0.094] | +0.023 → +0.050; +0.026 [−0.044, +0.133] | −0.016 → −0.126; −0.110 [−0.242, +0.042] |
| Economics | +0.026 → +0.026; −0.001 [−0.032, +0.030] | +0.027 → +0.026; −0.001 [−0.034, +0.030] | −0.011 → −0.044; −0.034 [−0.116, +0.049] |
| Financials | +0.020 → +0.054; +0.035 [−0.007, +0.074] | −0.012 → +0.060; +0.072 [+0.000, +0.154] | +0.019 → +0.039; +0.020 [−0.023, +0.062] |

Sports is the only category whose change has an interval excluding zero on all three clocks. Outside Sports, only two of the
fifteen intervals exclude zero, both upward: Climate and Weather at B1 and, barely, Financials in E4a.

## Shah (2026)

Darsh Shah, "Why the Last Trade Is the Wrong Price", 14 October 2026, SSRN 7658058, read in full from Zenodo.

- **Early closing: not discussed.** It does not mention `can_close_early` or `close_time` being moved. It notes that game markets
  stay open until the winner is known, and shows that 99.7% of last prices in 600 MLB markets sit at ≤2c or ≥98c.
- **Recommended price:** the last trade at least 30 minutes before the **scheduled start**, read from the ticker, looking
  back up to 48 hours; for 15-minute Bitcoin markets, a fixed minute inside the window. It also suggests quotes at a fixed time.
- **What it finds there:** no bias distinguishable from zero (810 MLB games, 4,000 Bitcoin windows). It says this does not
  contradict Bürgi, Deng and Whelan, whose bias is in the tails, where it has almost no data.
- **For us:** it supports the day-0 result. *Corrected:* this bullet used to propose Shah's clock, a price shortly before the
  scheduled start, as the next check. It cannot serve a before/after comparison. `occurrence_datetime` is present for no PRE
  contract and 36% of POST, and it looks like a scheduled end. Addendum 9 uses `expected_expiration_time` instead.

## Checks

- Every estimator with a stored result was first run on the stored data and returned it: largest difference 7e-12. The
  maker margin matches on all 370,651,154 trade sides.
- The faster code is tested against the code it replaces, layer by layer and price by price. The rebuilt day-0 prices equal the
  panel's for all 424,646 contracts.
- Reproduce: `python tools/fetch_market_timing.py`, then `python tools/run_second_pass.py`.

## Appendix

Event-study coefficients, by month from adoption:

| k | Stored | Repaired |
|---|---|---|
| -6 | −0.0428 [−0.0988, +0.0131] | −0.0428 [−0.0988, +0.0131] |
| -5 | −0.0187 [−0.1410, +0.1037] | −0.0187 [−0.1410, +0.1037] |
| -4 | −0.0975 [−0.2690, +0.0740] | −0.0975 [−0.2690, +0.0740] |
| -3 | +0.0016 [−0.1225, +0.1257] | +0.0016 [−0.1225, +0.1257] |
| -2 | −0.0235 [−0.1039, +0.0569] | −0.0235 [−0.1039, +0.0569] |
| 0 | −0.0092 [−0.0598, +0.0414] | −0.0092 [−0.0598, +0.0415] |
| 1 | +0.0179 [−0.0365, +0.0724] | +0.0180 [−0.0365, +0.0724] |
| 2 | −0.0120 [−0.0691, +0.0450] | −0.0120 [−0.0691, +0.0451] |
| 3 | −0.0771 [−0.1441, −0.0102] | −0.0771 [−0.1441, −0.0101] |
| 4 | −0.0826 [−0.1496, −0.0157] | −0.0819 [−0.1488, −0.0150] |
| 5 | −0.0462 [−0.1185, +0.0261] | −0.0462 [−0.1184, +0.0261] |
| 6 | −0.0210 [−0.0713, +0.0293] | −0.0209 [−0.0712, +0.0295] |
| 7 | −0.0552 [−0.1230, +0.0127] | −0.0550 [−0.1228, +0.0129] |
| 8 | −0.0242 [−0.0746, +0.0261] | −0.0249 [−0.0752, +0.0255] |
| 9 | −0.0037 [−0.0515, +0.0441] | +0.0060 [−0.0409, +0.0530] |

δ̄ by lookback day:

| Day | δ̄_fee, stored | δ̄_fee, repaired | δ̄_pub, stored | δ̄_pub, repaired |
|---|---|---|---|---|
| 0 | +0.0117 | +0.0117 | −0.0153 | −0.0144 |
| 1 | +0.0978 | +0.0978 | −0.0264 | −0.0356 |
| 2 | +0.0056 | +0.0057 | +0.0128 | +0.0019 |
| 3 | +0.0153 | +0.0153 | +0.0158 | +0.0051 |
| 4 | +0.0125 | +0.0125 | +0.0170 | +0.0031 |
| 5 | +0.0534 | +0.0534 | −0.0316 | −0.0441 |
| 6 | +0.0379 | +0.0378 | −0.0179 | −0.0226 |
| 7 | +0.0018 | +0.0019 | −0.0187 | −0.0170 |
| 8 | +0.0115 | +0.0115 | −0.0119 | −0.0120 |
| 9 | −0.0077 | −0.0076 | −0.0057 | −0.0035 |
| 10 | +0.0226 | +0.0227 | −0.0147 | −0.0120 |

Fee ribbon, maker margin by assumed maker rate:

| Rate | Stored | Repaired |
|---|---|---|
| 0.00000 | +4.5444% | +4.5444% |
| 0.00875 | +4.4453% | +4.4360% |
| 0.01069 | +4.4302% | +4.4196% |
| 0.01264 | +4.4156% | +4.4039% |
| 0.01458 | +4.4006% | +4.3875% |
| 0.01653 | +4.3851% | +4.3708% |
| 0.01847 | +4.3701% | +4.3545% |
| 0.02042 | +4.3531% | +4.3361% |
| 0.02236 | +4.3376% | +4.3193% |
| 0.02431 | +4.3224% | +4.3028% |
| 0.02625 | +4.3076% | +4.2868% |
