# Third and last pass: a scheduled clock, and a price without bounce

Specification: [`docs/analysis_plan.md`](../../docs/analysis_plan.md), Addendum 9, pushed (cd3d6a2) before anything here was
computed, and its note (4923b70), pushed before the quotes were analyzed. Post hoc. Full output: [`third_pass.json`](third_pass.json).
No further specification is added after this one. The locked files, the paper, the README and the SSRN text are unchanged.

**Corrected 2026-12-26 (Addendum 10).** The clean-controls fit is called a difference-in-differences nowhere below any more. It has no
baseline: it compares charged and never-charged series within the same months. The difference-in-differences is the two-way
fixed-effects fit, now on four clocks in [`fee_baseline.md`](fee_baseline.md). No number here changed.

ψ is the slope of (Y−P) on P: positive means favorite–longshot bias. PRE is up to April 2025, POST is May 2025 to
June 2026. Brackets are 95% intervals. S1 and S2 are the last trade 24 hours before `expected_expiration_time`; S1 keeps only
contracts still open then, S2 keeps all.

## Result

**1. The fee result does not pass its rule.** On S1 the within-month contrast is **+0.0244 [+0.0037, +0.0451]**, which excludes zero. So "no
detectable effect" may not be written as it stands. The other three clocks include zero, and the four estimates run from
+0.0020 to +0.0244. The fee is no longer the one conclusion that holds on every clock.

**2. After May 2025, the negative slope 24 hours after open is noise. Before May 2025 that is not settled.** On quoted
midpoints the POST slope is +0.0185 [−0.0206, +0.0567], against −0.0386 [−0.0771, +0.0018] from last trades on the same
contracts, a difference of +0.0571 [+0.0382, +0.0740]. In PRE the midpoint gives −0.0309 [−0.0709, +0.0132]. The two-sided
price says "noise" in both periods, but it has a flaw (part B) and in PRE the quotes do not back it.

**3. "The slope in Sports fell after May 2025" passes its rule.** The change is −0.111 [−0.172, −0.054] on S1 and
−0.094 [−0.178, −0.012] with the two-sided price 24 hours after open. It is negative with an interval excluding zero on every clock tried.
The negative **level** in POST is another matter. Quotes do not support it: 24 hours after open the midpoint gives
+0.001 [−0.055, +0.055], against −0.060 [−0.114, −0.006] from last trades.

**4. The publication effect is not a finding.** The interval lies below zero on one of the three clocks. 30% of the
weight sits on Financials, whose baseline period, May to 7 September 2025, holds 51 events. In the estimate behind
"vanished", −0.0351, that one category contributes −0.0398. All the others together add +0.0047.

**5. A claim of the second pass is withdrawn.** It said ψ is lower in POST than in PRE on every clock. On S1 the change is
−0.0142 [−0.0302, +0.0014] and on S2 −0.0107 [−0.0224, +0.0019], both including zero.

## Reading rules

| Rule | Outcome |
|---|---|
| 1. Every sentence about ψ names its clock and price | Followed here |
| 2. "The negative slope is noise" | By the letter: yes for PRE and POST 24h after open and for PRE on S1; does not apply to POST on S1. **Quotes, taken only 24h after open, support it in POST and not in PRE** |
| 3. "The slope in Sports fell after May 2025" | **Passes** |
| 4. "No detectable effect" of the fee | **Fails**: the interval on S1 excludes zero |
| 5. Publication is a finding | **No**. Both labels stay reported, "indeterminate" before the repair and "vanished" after. The §5 trigger is not acted on |
| 6. No composition percentage | None given |

## All clocks and prices

| Clock | Price | ψ_PRE | ψ_POST | A | ψ_POST at the PRE mix | W1 | Sports PRE | Sports POST |
|---|---|---|---|---|---|---|---|---|
| All prices (primary) | last trade | +0.025 [+0.013, +0.037] | +0.002 [−0.001, +0.004] | −0.024 [−0.036, −0.010] | +0.025 [+0.017, +0.033] | +0.000 [−0.015, +0.014] | +0.074 [+0.041, +0.109] | +0.002 [−0.001, +0.006] |
| Lookback days 1–10 | last trade | +0.021 [+0.004, +0.037] | −0.024 [−0.030, −0.019] | −0.046 [−0.063, −0.028] | +0.024 [+0.013, +0.034] | +0.003 [−0.016, +0.024] | +0.104 [+0.050, +0.156] | −0.040 [−0.049, −0.030] |
| 24h before close | last trade | +0.011 [−0.001, +0.023] | −0.037 [−0.043, −0.032] | −0.048 [−0.062, −0.035] | +0.029 [+0.021, +0.037] | +0.019 [+0.004, +0.032] | +0.056 [−0.004, +0.109] | −0.034 [−0.042, −0.026] |
| 24h after open | last trade | −0.028 [−0.043, −0.014] | −0.052 [−0.058, −0.047] | −0.024 [−0.039, −0.008] | −0.014 [−0.033, +0.002] | +0.014 [−0.011, +0.036] | +0.039 [−0.030, +0.103] | −0.047 [−0.056, −0.039] |
| 72h after open | last trade | −0.010 [−0.036, +0.014] | −0.048 [−0.056, −0.041] | −0.038 [−0.064, −0.011] | −0.036 [−0.076, −0.004] | −0.026 [−0.074, +0.016] | +0.070 [+0.007, +0.137] | −0.038 [−0.048, −0.027] |
| **S1**, 24h before scheduled end, still open | last trade | −0.030 [−0.044, −0.016] | −0.044 [−0.050, −0.039] | −0.014 [−0.030, +0.001] | +0.017 [+0.003, +0.031] | +0.047 [+0.028, +0.069] | +0.066 [+0.012, +0.127] | −0.046 [−0.055, −0.037] |
| **S2**, the same, closed ones included | last trade | −0.010 [−0.022, +0.001] | −0.021 [−0.025, −0.017] | −0.011 [−0.022, +0.002] | +0.021 [+0.013, +0.028] | +0.031 [+0.017, +0.045] | +0.061 [+0.015, +0.109] | −0.026 [−0.033, −0.018] |
| 24h after open, both sides traded | last trade | −0.025 [−0.041, −0.012] | −0.007 [−0.013, −0.001] | +0.018 [+0.004, +0.035] | +0.008 [−0.007, +0.023] | +0.033 [+0.013, +0.054] | +0.104 [+0.024, +0.188] | −0.018 [−0.027, −0.008] |
| 24h after open, both sides traded | **two-sided** | +0.019 [+0.003, +0.033] | +0.027 [+0.021, +0.033] | +0.007 [−0.008, +0.024] | +0.033 [+0.017, +0.049] | +0.014 [−0.005, +0.036] | +0.116 [+0.034, +0.202] | +0.021 [+0.012, +0.031] |
| S1, both sides traded | last trade | −0.024 [−0.039, −0.009] | +0.002 [−0.004, +0.008] | +0.027 [+0.010, +0.043] | +0.019 [+0.008, +0.030] | +0.044 [+0.026, +0.063] | +0.120 [+0.068, +0.176] | −0.006 [−0.017, +0.006] |
| S1, both sides traded | **two-sided** | +0.021 [+0.006, +0.036] | +0.025 [+0.019, +0.031] | +0.004 [−0.013, +0.020] | +0.039 [+0.028, +0.050] | +0.018 [+0.000, +0.038] | +0.141 [+0.087, +0.200] | +0.022 [+0.009, +0.033] |
| 24h after open, quote sample | last trade | −0.050 [−0.093, −0.005] | −0.039 [−0.077, +0.002] | +0.011 [−0.046, +0.067] | −0.107 [−0.243, +0.034] | −0.053 [−0.204, +0.088] | −0.038 [−0.281, +0.180] | −0.060 [−0.114, −0.006] |
| 24h after open, quote sample | **quote midpoint** | −0.031 [−0.071, +0.013] | +0.019 [−0.021, +0.057] | +0.049 [−0.011, +0.104] | −0.043 [−0.175, +0.078] | −0.008 [−0.152, +0.116] | −0.041 [−0.283, +0.176] | +0.001 [−0.055, +0.055] |

The first five rows restate earlier passes; their Sports intervals are recomputed with the same bootstrap as the rest. Rows
marked "both sides traded" and "quote sample" cover fewer contracts, so they compare with their own partner row and not with
the rows above.

## A. The clock set by the schedule

**It counts as another clock set by the close.** Rule: treat it so if more than 5% of early-closed contracts have
`expected_expiration_time` within a minute of the close.

| Period | Contracts that… | Contracts | Field equals the close | Field equals settlement |
|---|---|---|---|---|
| PRE | closed on a second other than :00 | 4,092 | 0.81% | 0.27% |
| PRE | closed over 24h before latest expiration | 30,592 | 10.96% | 0.14% |
| PRE | all | 33,140 | 11.88% | 0.13% |
| POST | closed on a second other than :00 | 312,998 | 1.67% | 0.80% |
| POST | closed over 24h before latest expiration | 374,161 | 3.13% | 0.77% |
| POST | all | 391,424 | 5.69% | 0.74% |

The 11% in PRE is over the line, so the rule applies. I do not think the field is
rewritten. My second definition was too wide: it takes in 92% of PRE contracts, and most of those closed on a
whole minute, as a timetable would, where the two times agree by design. Where an event closed the market, the share is
0.8% and 1.7%. But the rule was fixed in advance, and S1 does sit
near the close: a median 15 hours before it in PRE and 23 in POST. So S1 is not a second independent clock beside
24 hours after open, wherever the rules below use it.

Contracts, with the YES rate in brackets:

| Group | In scope | S1 | In S2 but not S1 | Opened after the clock | No trade by the clock |
|---|---|---|---|---|---|
| PRE | 33,222 | 24,331 (24.1%) | 2,800 (42.9%) | 2,431 (48.3%) | 3,578 (15.8%) |
| POST | 391,424 | 223,041 (36.0%) | 47,272 (31.1%) | 8,335 (48.7%) | 112,776 (44.6%) |
| Sports PRE | 1,177 | 908 (30.9%) | 61 (24.6%) | 92 (41.3%) | 116 (44.0%) |
| Sports POST | 255,286 | 131,314 (40.0%) | 18,941 (17.2%) | 6,954 (50.3%) | 98,077 (45.4%) |

**Signs.** S1 and S2 agree on the sign of all five pooled quantities. Distinguishable from zero in both: ψ_POST
(negative), ψ_POST at the PRE mix (positive) and W1 (positive). ψ_PRE is negative in both, but on S2 its interval includes zero.

Addendum 9 expected S1 to land near "24h before close". In PRE it did not: ψ_PRE is −0.030 [−0.044, −0.016] on S1 and
+0.011 [−0.001, +0.023] there. Two clocks a median nine hours apart, on partly different contracts, disagree on the sign.

## B. Is the negative slope noise?

### B1. The two-sided price

| Clock | Group | Contracts | ψ, last trade | ψ, two-sided | Difference | Rule 2 |
|---|---|---|---|---|---|---|
| 24h after open | PRE | 21,654 | −0.0255 [−0.0412, −0.0117] | +0.0195 [+0.0029, +0.0331] | +0.0449 [+0.0404, +0.0496] | **noise** |
| 24h after open | POST | 158,730 | −0.0073 [−0.0129, −0.0014] | +0.0267 [+0.0208, +0.0329] | +0.0340 [+0.0324, +0.0356] | **noise** |
| 24h after open | Sports PRE | 463 | +0.1035 [+0.0241, +0.1876] | +0.1156 [+0.0339, +0.2023] | +0.0121 [−0.0056, +0.0297] | — |
| 24h after open | Sports POST | 86,092 | −0.0179 [−0.0267, −0.0083] | +0.0212 [+0.0119, +0.0310] | +0.0391 [+0.0365, +0.0416] | — |
| S1 | PRE | 21,194 | −0.0244 [−0.0388, −0.0090] | +0.0206 [+0.0056, +0.0363] | +0.0450 [+0.0402, +0.0497] | **noise** |
| S1 | POST | 145,381 | +0.0022 [−0.0038, +0.0083] | +0.0247 [+0.0185, +0.0308] | +0.0225 [+0.0210, +0.0239] | does not apply |
| S1 | Sports PRE | 703 | +0.1197 [+0.0677, +0.1764] | +0.1407 [+0.0866, +0.1998] | +0.0211 [−0.0014, +0.0438] | — |
| S1 | Sports POST | 72,307 | −0.0058 [−0.0173, +0.0055] | +0.0216 [+0.0093, +0.0329] | +0.0273 [+0.0242, +0.0303] | — |

| Clock | Group | Var(P), last | Var(P), two-sided | Gap, mean / median | Gap below zero | Age of newer trade | Age of older |
|---|---|---|---|---|---|---|---|
| 24h after open | PRE | 852 | 772 | +5.1c / +3.0c | 10% | 0.4h | 1.7h |
| 24h after open | POST | 968 | 897 | +3.9c / +2.0c | 11% | 0.3h | 1.7h |
| 24h after open | Sports PRE | 902 | 874 | +3.1c / +2.0c | 6% | 0.8h | 6.3h |
| 24h after open | Sports POST | 805 | 740 | +4.4c / +2.0c | 9% | 0.3h | 1.7h |
| S1 | PRE | 781 | 715 | +5.1c / +3.0c | 10% | 0.6h | 2.9h |
| S1 | POST | 925 | 884 | +3.1c / +1.0c | 10% | 0.5h | 3.1h |
| S1 | Sports PRE | 956 | 917 | +3.4c / +2.0c | 4% | 0.3h | 2.5h |
| S1 | Sports POST | 668 | 637 | +3.4c / +2.0c | 7% | 0.6h | 4.0h |

Two things limit what this shows.

- **The price has a flaw, so its positive sign is not evidence of bias.** Averaging an older and a newer price gives a positive
  slope even when both are calibrated. At 24 hours after open the push is at most +0.0397 in PRE and
  +0.0375 in POST, more than the estimates themselves. I missed this in Addendum 9; its note records it.
- **It covers part of the sample, and in POST the part where the problem was small.** Both sides had traded by 24 hours in
  82% of contracts in PRE and 64% in POST. On those, ψ_POST from last trades is only
  −0.007, against −0.052 on all.

### B2. Quotes

The bid–ask midpoint has neither flaw. 5,000 contracts per period, all with a quote.

| Set | Period | Contracts | ψ, last trade | ψ, midpoint | Difference |
|---|---|---|---|---|---|
| **Bid and ask both present** | PRE | 3,706 | −0.0500 [−0.0934, −0.0048] | −0.0309 [−0.0709, +0.0132] | +0.0190 [+0.0022, +0.0375] |
| **Bid and ask both present** | POST | 3,934 | −0.0386 [−0.0771, +0.0018] | +0.0185 [−0.0206, +0.0567] | +0.0571 [+0.0382, +0.0740] |
| Spread at most 10c | PRE | 3,166 | −0.0134 [−0.0619, +0.0306] | −0.0158 [−0.0635, +0.0278] | −0.0024 [−0.0120, +0.0072] |
| Spread at most 10c | POST | 3,387 | +0.0108 [−0.0274, +0.0483] | +0.0208 [−0.0187, +0.0585] | +0.0100 [−0.0028, +0.0227] |
| All quotes, one-sided included | PRE | 5,000 | −0.0275 [−0.0604, +0.0033] | −0.0302 [−0.0605, −0.0013] | −0.0027 [−0.0172, +0.0122] |
| All quotes, one-sided included | POST | 5,000 | −0.0425 [−0.0708, −0.0129] | +0.0052 [−0.0230, +0.0343] | +0.0477 [+0.0318, +0.0660] |

| Period (both sides present) | Spread, median / mean | Last trade at or above ask | At or below bid | Age of last trade | Var(P), last | Var(P), midpoint | Last trade from midpoint | Two-sided from midpoint |
|---|---|---|---|---|---|---|---|---|
| PRE | 4c / 8.5c | 35% | 30% | 0.5h | 686 | 661 | 3.8c | 3.8c |
| POST | 3c / 7.2c | 55% | 26% | 0.6h | 753 | 689 | 3.7c | 3.1c |

- **POST: noise.** The difference excludes zero in the main set and on all quotes (+0.0477 [+0.0318, +0.0660]), and no negative slope is left.
  Where the spread is at most 10c, last trades show none either (+0.0108 [−0.0274, +0.0483]), which points to wide markets as the source.
- **PRE: not settled.** The midpoint removes +0.019 of a slope of −0.050 in the main set, and nothing on all quotes, where ψ
  stays at −0.0302 [−0.0605, −0.0013].
- **The quotes disagree with the two-sided price in PRE.** On the same 3,018 contracts it lies +0.0321 [+0.0118, +0.0514] above the midpoint, the
  direction of its flaw. In POST the two agree (+0.0068 [−0.0098, +0.0226]).
- **At 24 hours after open, quoted midpoints show no favorite–longshot bias distinguishable from zero in either period** (main
  set). The precision is about ±0.04, so a bias the size of the one counted from the close could be missed.
- In POST 55% of last trades were at or above the ask, close to the 52% pm-calibration reports for thin Kalshi markets.

## C. The fee

Within-month contrast (clean controls, no baseline), repaired series, last trades:

| Clock | δ | Treated rows | Control rows | Treated series |
|---|---|---|---|---|
| All prices | +0.0020 [−0.0103, +0.0143] | 148,646 | 1,156,051 | 98 |
| Without lookback day 0 | +0.0155 [−0.0050, +0.0361] | 118,099 | 766,673 | 98 |
| 24h after open | +0.0075 [−0.0138, +0.0289] | 20,016 | 251,805 | 76 |
| **S1** | +0.0244 [+0.0037, +0.0451] | 24,097 | 219,480 | 82 |

- **How much weight S1 carries.** It is one interval of four that excludes zero, with no correction for having looked four times, and it
  is on a clock that drops contracts partly by outcome. It is also positive: the slope is higher in charged series, not lower.
  These are reasons not to announce an effect. They do not restore "no detectable effect".
- **The event study shows no shift.** Mean post-treatment coefficient minus mean pre-treatment one: **−0.0002 [−0.0446, +0.0443]**
  (means −0.0303 and −0.0302). The joint test, p = 0.0065, measures every month
  from month −1 alone, which is a high one. This gives no support to "the fee moved the bias for a while", though it tests the average
  and not single months. The interval is wide: it allows ±0.04.

## D. Publication

| Clock | δ̄_pub | ψ̄_R1 on the same prices | Label |
|---|---|---|---|
| All prices, before the repair (locked) | −0.0311 [−0.0637, +0.0014] | +0.0254 | indeterminate |
| All prices, after the repair | −0.0351 [−0.0694, −0.0008] | +0.0254 | vanished |
| **Without day 0** | −0.0328 [−0.0853, +0.0197] | +0.0214 | indeterminate |
| **24h after open** | −0.2465 [−0.3183, −0.1746] | −0.0278 | none: ψ̄_R1 is not positive |
| **S1** | −0.0289 [−0.0644, +0.0065] | −0.0301 | none: ψ̄_R1 is not positive |

Financials in the baseline period, May to 7 September 2025:

| Clock | Contracts | Events | Its δ | Its contribution to δ̄_pub |
|---|---|---|---|---|
| All prices, after the repair | 105 | 51 | −0.131 (0.055) | −0.0398 of −0.0351 |
| Without day 0 | 73 | 36 | −0.145 (0.075) | −0.0443 of −0.0328 |
| 24h after open | 20 | 13 | −0.744 (0.111) | −0.2268 of −0.2465 |
| S1 | 55 | 28 | −0.111 (0.047) | −0.0338 of −0.0289 |

The large value at 24 hours after open is 20 contracts in 13 events, not a market-wide change.

## Sports

| Clock and price | PRE | 1 May – 7 Sep 2025 | From 8 Sep 2025 | Change, PRE to POST | PRE events |
|---|---|---|---|---|---|
| All prices, last trade | +0.074 [+0.041, +0.109] | +0.013 [−0.006, +0.032] | +0.002 [−0.002, +0.005] | −0.072 [−0.106, −0.039] | 354 |
| Days 1–10, last trade | +0.104 [+0.050, +0.156] | +0.006 [−0.025, +0.039] | −0.043 [−0.052, −0.033] | −0.143 [−0.196, −0.090] | 321 |
| 24h before close, last trade | +0.056 [−0.004, +0.109] | −0.035 [−0.068, −0.004] | −0.035 [−0.042, −0.026] | −0.090 [−0.145, −0.034] | 332 |
| 24h after open, last trade | +0.039 [−0.030, +0.103] | −0.057 [−0.101, −0.013] | −0.047 [−0.056, −0.039] | −0.086 [−0.150, −0.017] | 314 |
| 72h after open, last trade | +0.070 [+0.007, +0.137] | −0.034 [−0.086, +0.013] | −0.038 [−0.048, −0.027] | −0.108 [−0.173, −0.043] | 198 |
| **S1**, last trade | +0.066 [+0.012, +0.127] | −0.037 [−0.072, −0.003] | −0.047 [−0.056, −0.038] | −0.111 [−0.172, −0.054] | 283 |
| S2, last trade | +0.061 [+0.015, +0.109] | −0.034 [−0.069, −0.002] | −0.025 [−0.033, −0.018] | −0.087 [−0.134, −0.040] | 294 |
| **24h after open, two-sided** | +0.116 [+0.034, +0.202] | −0.059 [−0.127, +0.008] | +0.023 [+0.014, +0.033] | −0.094 [−0.178, −0.012] | 230 |
| S1, two-sided | +0.141 [+0.087, +0.200] | −0.012 [−0.052, +0.028] | +0.023 [+0.010, +0.034] | −0.119 [−0.180, −0.063] | 239 |

PRE rests on 230 to 354 events. The flaw of the two-sided price does not produce the fall: its largest possible push is
greater in POST (+0.044) than in PRE (+0.020). The quote sample cannot check the change, because it holds only
123 PRE Sports contracts.

## What nothing here addresses

- **The volume filter.** The study keeps contracts with at least $1,000 of lifetime volume, which is measured after the price.
  pm-calibration reports that a $10,000 floor alone lowers its Kalshi logistic slope from 1.06 to 0.72, the direction of a negative ψ.
  What is left of the negative slope in PRE may be this, noise, or beliefs. It belongs in the paper as a limitation.
- **Noise in the fee, publication and Sports comparisons.** Parts C and D use last trades. If the bounce changed differently in charged
  and uncharged series, it would show up as an effect.
- **The scheduled time** is the field's last value. A postponed game may have had an earlier one.

## Checks

- Results that restate earlier passes match them: largest difference 3e-12. The last trade at 24 hours after open, rebuilt from
  its two sides, falls at the second pass's instant for every contract.
- The taker-side prices are tested against the panel's own lookup, the shared draws against Addendum 7's bootstrap, and the mean
  contrast on data with a planted odd month.
- Reproduce: `python tools/fetch_open_quotes.py`, then `python tools/run_third_pass.py`.
