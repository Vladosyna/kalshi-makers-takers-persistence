# Paper A: sentences that did not match the code, and what became of them

The manuscript of 26 December 2026 was read against the code, the plan and the result files. The numbers matched their sources,
but 23 sentences around them did not say what the code does. Two more errors, 24 and 25, turned up when the numbers quoted from
other papers were read at the source. The author corrected the text on 1 January 2027, and each entry was then checked again in the
new version. **All 25 are fixed.** Entry 20 took two attempts. The new text drew four smaller objections, also fixed: part E.

## A. Had to change

**1. The slope of −0.030 before the scheduled end, called distinguishable from zero** (abstract, Sections 1 and 5.1)
Addendum 9, part A fixed a rule for this clock: a slope differs from zero only if the intervals of **both** versions exclude zero,
contracts still open and all contracts. The second is −0.010 [−0.022, 0.001].
**Fixed.** The range ends at −0.028, 24 hours after opening. Section 5.1 states the rule and its result, and Table A2 has a row for it.

**2. "Under the first list it reached 8.0% of the markets … and 61% of their volume"** (7.1)
These shares cover 13 May to 7 July, when two lists were in force. The first alone, to 4 June, reached 8.1% and 40%.
**Fixed.** "Under the first two lists, up to 7 July". Addendum 2 of the plan has the same mislabel and stays as written.

**3. The sample is smaller "mainly because Kalshi no longer serves quotes"** (3)
Missing quotes are 3,257 of the 13,060 contracts we are short, a quarter. The 24-hour filter removes 5,152 and spreads that
really are wider than 20 cents remove 3,298. Before either filter we hold 1,336 fewer than their final count.
**Fixed.** Paper B said the same in stronger words and is corrected too.

**4. "contracts that traded at least $1,000 over their life"** (3)
The filter is 1,000 contracts, not dollars.
**Fixed.** The text gives the original's wording, our reading and the reason for it.

**5. "closing day"** (Sections 1, 4.2, 5.1, 5.2; Tables 1 and 3)
The price is the last trade before the close, whatever day it was made on. For 23% of the earlier contracts and 15% of the later
ones that was before the closing day.
**Fixed.** "Final trade" throughout, defined in Table 1.

**6. "Before each pass we wrote down and published …"** (1, Appendix A)
Addendum 7 was committed before its results and pushed together with them. The event study was recorded after it had been run.
**Fixed.** Publication in advance is claimed from Addendum 8 on, and the event study is named as the exception.

**7. "only the within-month contrast has been computed under more than one clock"** (8.2) **and "no estimate changed"** (Table A1)
Both became false when the difference-in-differences was computed on three more clocks.
**Fixed.** The first is gone, the second says what was computed.

## B. Should have changed

**8. "The earlier period reproduces the published results"** (3) Two of five years were quoted, the two closest.
**Fixed.** All five years, the pooled slope, and the average maker return, which does not reproduce.

**9. Bootstrap or clustered standard errors** (4.1) The text did not say which table uses which.
**Fixed.** Tables 2 to 4, 6 to 8, B2 and C1 to C3 and both figures are assigned. Table B1 is not in the list; it uses clustered standard errors.

**10. Two definitions of sports** (Tables 7 and C2) The rows for the standard sample, prior days and 24h before close leave out 25,316
sports contracts whose category was recovered.
**Fixed.** Both notes say so.

**11. Shares at the ask and the bid, and spreads** (5.3) They refer to contracts quoted on both sides, not to all 5,000.
**Fixed.**

**12. How the quotes were sampled** (5.3) Drawn in proportion to each category from contracts with a trade within 24 hours; the quote is the last hourly record.
**Fixed.**

**13. "no bias in either direction is distinguishable from zero"** (abstract, 1) True only for contracts quoted on both sides.
**Fixed.** The condition is in Section 1; the abstract no longer makes the claim.

**14. "The standard deviation of prices in our samples is about 27 cents"** (4.4) Only in the quote sample; elsewhere it is 29 to 37.
**Fixed.**

**15. "It charged the ones with the most active market making"** (7.2) Nothing in the repository measures that.
**Fixed.** "Some of the most heavily traded ones", which the volume shares support.

**16. "a flat 0.25 cents per contract"** (7.1) Rounded up to the next cent on each order.
**Fixed.**

**17. "extended to 39, 48, 101 and finally 111"** (7.1) The last step also dropped six series, and from that day our treatment variable uses 103, not 111.
**Fixed.** "Later versions of the list had …", and the 103 are named.

**18. Conditions shortened in Table A2** (rows on persistence, sports and noise)
**Fixed.** All three rows give the full condition.

**19. "with an interval of ±0.045"** (7.3) The half-width is 0.0444.
**Fixed.** ±0.044.

## C. Small

**20. "The tape holds 376,760,957 trades"** (3) It did not say of which contracts.
**Fixed**, at the second attempt. The first gave these trades to the 424,646 contracts of the sample, but the tape holds them for 425,825.
The sentence now has the sample's own number, 375,535,880 (`reports/r1/sample_checks.json`).

**21. "the majority of listings"** (1) The majority of our sample; listings were not counted.
**Fixed.**

**22. "The standard sample is the construction of Bürgi, Deng and Whelan"** (4.2) That a day without a trade keeps the previous price is our inference.
**Fixed.** The text says so and gives the reason. The reason was first their average of 3.39 prices per contract, which does not decide between the rules,
and is now their Tables 1 and 5: `docs/r1_reproduction_findings.md`, Section 2.2. "Fewer than 1%" holds for each day taken alone, and the sentence says
that. Over all days together it could reach 1.2% of their contracts.

**23. "five months before", "ten months after"** (7.3) The outer points pool several months.
**Fixed.**

## D. Found at the source

**24. Gatto's slope of "0.022 with a standard error of 0.008"** (2)
The two numbers stand in different places on his page. 0.022 is his slope for the year 2022, and 0.008 his slope for the price 24 hours before the
final trade, before April 2025.
**Fixed.** After April 2025 he reports 0.023 (0.004) for prices counted back from the final trade and 0.043 (0.006) for the price 24 hours before it.

**25. "two inputs that most studies mention only in passing"** (1)
Not fair to the paper we build on. Table 5 of Bürgi, Deng and Whelan has a separate slope for the final price and for each of the ten days before it,
all eleven positive.
**Fixed.** The phrase is gone, and Sections 2, 5.1 and 5.2 use their table.

Read at the source on 1 January 2027: the original's Tables 1 and 5, its slope of 0.034 and its returns of −9.64%, −31.46% and 2.6%; Gatto; pm-calibration; the
trade count of Becker. What the other cited papers are said to find was not checked.

## E. Objections to the text of 1 January 2027

- **Gatto's two periods are not the same mix** (2, 6.3). His estimates after April 2025 cover economics, weather and financial series. His earlier sample has
  39,711 contracts, more than our 33,222 for all categories, so it must cover more than those three. His rise from 0.008 to 0.043 is therefore partly a
  change of mix. The inference is indirect, and the text says so. **Fixed.**
- **"It runs from +0.025 to −0.028"** (abstract). Table C1 has a lower value, −0.030, which the rule of entry 1 does not let count as different from zero.
  The abstract now names the two moments instead of a range. **Fixed.**
- **Which standard errors Table B1 has** (4.1) was not said. They are clustered by event within each category, or come from a wild cluster bootstrap where a
  category has fewer than 50 events. Section 4.1 lists the table, and a note under it gives the exception. **Fixed.**
- **"A price cannot go beyond 1 or 99 cents"** (1; similar in the abstract and 4.3). True of every price before May 2025. In the later period 22,771 of
  1,205,713 prices (1.9%) and 11,236 of 391,424 final trades (2.9%) lie outside, because some markets trade in steps of a tenth of a cent. Most closed
  in May and June 2026. It does not touch a result: the slope of final trades at the edge is +0.020 with these prices and without them.
  Counts: `grid` in `reports/r1/sample_checks.json`. **Fixed.** The abstract and Section 1 say "rarely". Section 4.3 gives the 2.9%, says that no earlier
  price lies outside, and that the mechanical value is smaller for these. `tools/paper_a_checks.py` takes both from `grid`.
