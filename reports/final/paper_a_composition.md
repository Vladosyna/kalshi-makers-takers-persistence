# Which Price, Which Mix? Measuring the Favorite–Longshot Bias in a Growing Prediction Market

### Evidence from Kalshi, 2021–2026

**Vladyslav Yurchyna**
Independent Researcher
vlad.yurchina@outlook.com

*This version replaces a paper posted on 29 August 2026 as "Composition Shift and the Measurement of Bias in a Growing Prediction Market" (SSRN 7364100). That version reported that composition accounted for 41% of a rise in the bias in 2025. The calculation was wrong and the result is withdrawn (Section 6.2). Its estimate for the maker fee was presented as a difference-in-differences and was not one (Section 7.2).*

---

## Abstract

Tests for bias in prediction markets need a price for each contract and a pool of contracts. On a fast-growing venue those choices can decide the result. We estimate the favorite–longshot slope on 424,646 Kalshi contracts under seven rules for reading the price. For contracts closed before May 2025 it is +0.025 on the usual sample and −0.028 a day after opening, both distinguishable from zero. Final trades give a positive slope mechanically: most come once the outcome is clear, but prices rarely pass 1 or 99 cents. Early trades give a negative one, partly from bid–ask bounce. Sports went from 4% to 57% of prices, and the contribution of composition is not identified. Read literally, the same data say that the bias persisted, strengthened, appeared or was never there. The effect of Kalshi's 2025 maker fee is too imprecise to sign. Studies should state price, moment and mix.

**Keywords:** prediction markets, favorite–longshot bias, forecast evaluation, calibration, microstructure noise, composition effects
**JEL:** C52, C53, G13, G14

---

## 1. Introduction

A prediction-market price is a forecast, and a large literature asks whether it is a good one. The standard test regresses the outcome, net of the price, on the price. A positive slope means that cheap contracts win less often than their prices say and expensive ones more often. This is the favorite–longshot bias, one of the most replicated findings in the study of betting (Thaler and Ziemba 1988; Ottaviani and Sørensen 2008; Snowberg and Wolfers 2010).

The test needs two inputs. One is a price for each contract, read at some moment in its life. The other is a pool of contracts. On a mature venue neither choice may matter much. This paper shows that on a venue that is growing quickly, and changing what it lists as it grows, both of them decide the answer.

Our setting is Kalshi, a federally regulated exchange in the United States on which contracts pay one dollar if a stated event happens. Its trades are public, and since Bürgi, Deng and Whelan (2026) documented a favorite–longshot bias on it, a series of papers has studied its calibration. In 2025 three things happened close together. Sports contracts arrived and became the majority of our sample. Kalshi began charging some liquidity providers. And the bias was publicly documented. Each invites a comparison of the bias before and after.

We make that comparison on 424,646 contracts under seven rules for when the price is read, which we call clocks. The results are as follows.

**The sign of the slope depends on the clock.** For contracts that closed before May 2025, the slope is +0.025 on the sample used in earlier work, which takes the final trade and prices from up to ten days before it. It is −0.028 for the last trade 24 hours after the contract opened. Both intervals exclude zero. The change is not caused by different contracts: on the same 26,444 contracts, the slope is −0.028 a day after opening and +0.030 at the final trade.

**Part of this is measurement.** Final trades are mostly made when the outcome is no longer in doubt, and since prices rarely go beyond 1 or 99 cents, such trades produce a positive slope mechanically. Prices from early in a contract's life are mostly trades at the bid or the ask, and that noise produces a negative slope. When we replace early last trades with quoted midpoints, on a sample of contracts quoted on both sides, no bias in either direction is distinguishable from zero.

**The mix cannot be separated out with one number.** Sports had a steep slope when it was 4% of the sample and almost none when it was 57%. Valued at the earlier slopes, the change in the mix raised the overall slope; valued at the later ones, it lowered it. Any statement that a given percentage of the change is composition depends on a choice that the data do not make.

**Together, these choices settle the question of persistence before any behavior is examined.** With the mix held at its earlier composition, the usual prices say the bias persisted, prices 24 hours before the close say it strengthened, prices 24 hours before the scheduled end say it appeared, and prices counted from the opening say it was never there. With the mix left free, the usual prices say it faded.

We then apply the lesson to a policy question. From Kalshi's own documents we reconstruct the 2025 maker fee and find that it was a surcharge on a list of series, which was revised four times in four months, and not an exchange-wide change. That permits a difference-in-differences design in which charged and uncharged series trade in the same months. The estimate is +0.015 with an interval from −0.011 to 0.040, and the interval includes zero under each of four clocks. This does not settle whether the fee changed the bias. An earlier draft reported a precise zero instead. Section 7 shows that it came from a comparison without a baseline.

The order in which we did this matters for how much weight it can bear. The fee design was fixed in July 2026, before any estimate for the later period existed. The comparison of clocks was not. It began when we found an error in an earlier draft, and it was carried out in three passes in December 2026. Before each pass we wrote down what would be computed and what could be concluded from it, and for the second and third passes we also published this first. Appendix A lists those rules, including the ones that our preferred conclusions failed.

Section 2 relates the paper to other work. Section 3 describes the data and Section 4 the measurement framework. Section 5 reports results by clock and price, Section 6 by mix, and Section 7 the fee. Section 8 discusses what follows for practice, and Section 9 concludes.

## 2. Related work

**Bias on Kalshi and other venues.** Bürgi, Deng and Whelan (2026) find a favorite–longshot bias on Kalshi through April 2025 and compare the returns of makers and takers. They also estimate the slope separately for the final price and for each of the ten days before it, and find it positive on all eleven. Our earlier period is their window, rebuilt from public data, and we add clocks that do not count back from the close. Becker (2026) splits returns on 72 million Kalshi trades by market role. Gatto (2026) repeats the Bürgi, Deng and Whelan analysis and extends it to October 2026 for economics, weather and financial series. Counting back from the final trade, he reports a slope of 0.023 with a standard error of 0.004 after April 2025, the value we find for the same kind of price at the earlier mix (Table 7). For the price 24 hours before the final trade he reports 0.008 (0.007) before and 0.043 (0.006) after, a rise of the kind we find 24 hours before the close. The second figure covers those three groups of series only. The first, to judge by the 39,711 contracts in his earlier sample, covers all categories, so part of the rise may be a change of mix. On Polymarket, Cardozo and Rivero-Wildemauwe (2026) find that the sign of the longshot return changes when contracts are grouped by event, which is a dependence on pooling of the kind we study here.

**When the price is read.** Page and Clemen (2013) find that prediction-market prices are well calibrated near expiry and biased far from it. Berg, Nelson and Rietz (2008) study accuracy at long horizons. Le (2026) shows that calibration on Kalshi and Polymarket varies jointly with subject and time to expiry, Kagan and Baiocchi (2026) report Kalshi's accuracy at fixed distances from the close, and Moshrefi (2026) documents a sharp change in the last minutes of sports contracts. These papers treat horizon as an economic variable. We add that the measured slope also moves with horizon because the price itself changes in kind, from a noisy trade early on to a near-certain one at the end. On Polymarket, Kampakis, Sun and Firoozye (2026) reach a related conclusion: for a fixed set of markets, calibration improves toward the close when time is counted back from the listed close, and stays flat or worsens when it is counted from events in the price path. They do not count from the opening, and they measure calibration error rather than the slope.

**Which trade is a price.** The closest paper is Shah (2026), who studies settled sports and weather markets and shows that a large apparent bias comes from last trades made after the winner was known. We find the same mechanism across all categories, derive the slope it produces, and show that a second problem works in the opposite direction early in a contract's life. That second problem is familiar in finance. Trades bounce between bid and ask (Roll 1984), and the noise biases statistics built from closing prices (Blume and Stambaugh 1983). The *pm-calibration* project (PDiTO 2026) reports that half of Kalshi's last trades in thin markets stand at or above the ask, and scores quoted midpoints at scheduled times instead.

**Composition.** Splitting a change in an average into a change in rates and a change in weights goes back to Kitagawa (1955), Oaxaca (1973) and Blinder (1973), and the reversal of a relation under aggregation to Simpson (1951). It has long been known that the split depends on whose rates value the change in weights. We claim no novelty for the arithmetic. The point is empirical: on this venue the dependence is large enough to change the sign.

**Staggered treatment.** Two-way fixed effects can compare newly treated units with ones treated earlier, which distorts the estimate when effects vary (de Chaisemartin and d'Haultfœuille 2020; Goodman-Bacon 2021). Callaway and Sant'Anna (2021) and Sun and Abraham (2021) restrict comparisons to clean controls while keeping each unit's own baseline. Section 7 shows what happens when the first is done without the second. Roth (2022) shows why passing a test for parallel trends is weak evidence when the test has little power, which applies to ours.

## 3. Data

All data come from Kalshi's public interface, which requires no account. Following Bürgi, Deng and Whelan (2026), we keep contracts that were open for at least 24 hours, closed with a bid–ask spread of at most 20 cents, and passed a volume filter. The original states that filter as $1,000. We apply it as 1,000 units traded, because units are what the interface reports and because this reading comes within 0.1% of the published number of events before the other filters are applied, while a reading in dollars removes about half of the sample. This leaves 424,646 contracts with 375,535,880 trades through June 2026. We call the 33,222 that closed by 30 April 2025 the *earlier period* and the 391,424 that closed from 1 May 2025 to 30 June 2026 the *later period*. Prices and outcomes refer to the YES side.

The earlier period reproduces the sign of the published slope in every year, at the same or smaller values. Ours are 0.041, 0.020, 0.022, 0.039 and 0.017 for 2021 to 2025, against 0.041, 0.023, 0.036, 0.048 and 0.021. Pooled, the slope is 0.025 against 0.034. The average return to makers at prices of 50 cents or more is +2.09% against +2.6%. One published figure does not reproduce, the average return over all maker contracts, which is −1.33% in our data and −9.64% in theirs.

Our sample is smaller, 33,222 contracts against 46,282. Kalshi no longer serves quotes for some markets, so the spread filter cannot be applied to them, and this accounts for about a quarter of the gap. Most of the rest comes from the 24-hour and spread filters themselves. We hold 44,946 contracts before applying them, which is fewer than the original reports after applying them, so the filters cannot have worked in the same way in both studies. We do not know why.

Categories are Kalshi's own. For 59,369 later contracts the interface returned neither a category nor a series. We recovered both from the event identifier, whose prefix names the series, and all of the series are in Kalshi's catalog. An earlier draft missed this gap. It matters in Section 7, because a contract with no series had been counted as never charged a fee.

## 4. Measuring the slope

### 4.1 The regression

For a contract with price *P* and outcome *Y*, equal to 1 if the event happens and 0 if not, we estimate

$$ Y - P = \alpha + \psi P + \varepsilon $$

following Mincer and Zarnowitz (1969). Prices are unbiased forecasts if both coefficients are zero. A positive ψ is the favorite–longshot bias and a negative ψ the reverse. Standard errors are clustered by event, because contracts on one event share its outcome. Tables 2, 3, 8, B1 and B2 and Figure 2 use these standard errors. Tables 4, 6, 7 and C1 to C3 and Figure 1 use a percentile bootstrap that resamples events, with 999 draws. The same slope can therefore have a slightly different interval in two tables.

### 4.2 Seven clocks

Table 1 lists the moments at which we read the price. In every case the price is the last trade at or before that moment, and a contract with no trade by then is left out.

**Table 1. Clocks**

| Clock | Moment | Prices per contract | Fixed in advance? |
|------------------------------------|----------------------------------------------|-------------------|-------------------------|
| Standard sample | The final trade before the close, and the last trade before the same time of day on each of the ten days before it | up to 11 | no, counts from the final trade |
| Prior days 1–10 | The standard sample without the final trade | up to 10 | no |
| 24h before close | 24 hours before the actual close | 1 | no |
| 24h before scheduled end, still open | 24 hours before the exchange's expected expiration, if the contract was still open | 1 | partly |
| 24h before scheduled end, all | The same; contracts already closed enter with their last trade | 1 | partly |
| 72h after open | 72 hours after opening | 1 | yes |
| 24h after open | 24 hours after opening | 1 | yes |

The standard sample follows Bürgi, Deng and Whelan (2026). The final trade is not always made on the day the market closes. A day without a trade keeps the previous price. Their text can be read as skipping such days, but their Tables 1 and 5 speak against it. Among contracts whose prices reach back to a given day or further, fewer than 1% have no price on that day. In our data skipping would leave 11% to 34% without one, depending on the day and on how days are counted.

The clocks differ in one respect that is easy to miss. Kalshi may close a market early once its event has happened, so any clock that counts back from the close is set partly by the outcome. A clock that counts from the opening is not.

### 4.3 What a late price does to the slope

Suppose the outcome is known and the contract still trades. The price will stand at the edge of the grid: 99 cents if the event happened and 1 cent if it did not. Then *Y* − *P* is +1 cent at the high price and −1 cent at the low one, and the slope is

$$ \psi = \frac{0.02}{0.98} = +0.0204 . $$

This is a favorite–longshot bias produced entirely by the minimum price increment. Nobody's beliefs are biased. In the earlier period no price lies beyond 1 or 99 cents. Later some markets trade in steps of a tenth of a cent, and 2.9% of final trades lie beyond those limits. For these the mechanical value is smaller.

### 4.4 What a noisy price does to the slope

Suppose *M* is a calibrated forecast, so that E[*Y* | *M*] = *M*, and we observe *P* = *M* + *u*, where *u* is unrelated to *M* and to the outcome. Then

$$ \psi = \frac{\mathrm{Var}(M)}{\mathrm{Var}(P)} - 1 = -\frac{\mathrm{Var}(u)}{\mathrm{Var}(P)} . $$

Noise in the price produces a negative slope, again without any bias in beliefs. It does not take much. In the quote sample of Section 5.3 the standard deviation of prices is about 27 cents, so an error of 4 to 6 cents gives a slope of −0.02 to −0.05. A trade at one side of a wide spread carries an error of that size. A price that is only old does not: if it was a calibrated forecast when it was made, the slope on it is still zero.

### 4.5 The mix

Let ψ(*s*, *w*) be the slope computed from the contracts of period *s*, reweighted so that categories have the shares they had in period *w*. For categories present in both periods, the change in the slope is ψ(1,1) − ψ(0,0), and it splits in two ways:

$$ [\psi(1,1)-\psi(1,0)] + [\psi(1,0)-\psi(0,0)] \;=\; [\psi(0,1)-\psi(0,0)] + [\psi(1,1)-\psi(0,1)] . $$

The first bracket on each side is a composition effect and the second a change within categories. The left side values the new mix at the later period's slopes and the right side at the earlier period's. If the two composition effects have different signs, no single share can be given, and we committed to that rule before computing them. "Within categories" is not the same as behavior: it also contains changes in the prices, horizons and series inside each category.

## 5. Results: which price

### 5.1 The sign depends on the clock

Figure 1 shows the slope for the two periods under each clock. The numbers are in Table C1.

![**Figure 1. The slope by clock and by price.** Points are estimates and bars are 95% intervals. Panel A uses all contracts with a trade by the stated moment. Panel B uses a random sample of contracts for which both a bid and an ask were quoted 24 hours after opening.](figures/figure1.png)

For the earlier period, the standard sample gives +0.025 [0.013, 0.037], the bias documented in the literature. Dropping the final trade leaves +0.021 [0.004, 0.037]. At 24 hours before the close the estimate is +0.011 and its interval includes zero; the original reports 0.017 with a standard error of 0.006 for the price 24 hours before the final trade. At 24 hours after opening the slope is negative, −0.028 [−0.043, −0.014]. The clock set by the schedule also gives negative estimates, −0.030 [−0.044, −0.016] for contracts still open at that moment and −0.010 [−0.022, 0.001] for all contracts. By a rule we had fixed, we call a slope on that clock different from zero only if both intervals exclude it, and here one does not. In the later period the standard sample gives +0.002 [−0.001, 0.004], and every other clock gives a negative slope with an interval that excludes zero.

The near-zero slope of the standard sample in the later period should not be read as an unbiased market. It combines a slope of +0.025 on final trades, which are a third of the sample, with one of −0.024 on the ten days before.

Clocks also select contracts, since a contract enters only if it has traded by the moment in question. Table 2 holds the contracts fixed.

**Table 2. The same contracts at different moments**

| Price taken at | Before May 2025 | After |
|-----------------------|-----------------------|-----------------------|
| 24h after open | −0.028 [−0.043, −0.013] | −0.052 [−0.058, −0.047] |
| 24h before close | +0.008 [−0.006, 0.023] | −0.043 [−0.049, −0.036] |
| Prior days 1–10 | +0.022 [−0.001, 0.045] | −0.031 [−0.038, −0.024] |
| Final trade | +0.030 [0.027, 0.033] | +0.024 [0.024, 0.025] |

*Contracts with a trade by 24 hours after opening: 26,444 in the earlier period and 247,623 in the later one. The first and last rows cover identical contracts. The middle rows cover those with a price at that moment.*

The slope rises from the opening to the close in both periods, and in both it changes sign on the way.

### 5.2 The final trade

Table 3 shows that the mechanism of Section 4.3 accounts for most of the slope on final trades.

**Table 3. Final trades**

| | Before May 2025 | After |
|----------------------------------|---------------------|---------------------|
| Final trades | 33,222 | 391,424 |
| At or below 2c, or at or above 98c | 76.0% | 87.9% |
| Of these, on the side that won | 99.87% | 99.95% |
| ψ, all final trades | +0.031 [0.028, 0.034] | +0.025 [0.025, 0.026] |
| ψ, prices at or beyond 2c and 98c | +0.020 [0.018, 0.021] | +0.020 [0.020, 0.020] |
| ψ, prices from 5c to 95c | +0.123 [0.101, 0.144] | +0.111 [0.101, 0.120] |

In the earlier period 76.0% of final trades were within two cents of 0 or 100, and in the later one 87.9%. At least 99.87% of those prices were on the side that won. Their slope is +0.020 in both periods, which is the mechanical value. The remaining prices, between 5 and 95 cents, have a large positive slope of their own. We do not interpret it. Trading stops at different moments in markets that are heading to YES and to NO, so the final trade in an undecided market is itself selected.

The original shows the same mark of near-certain outcomes. Its slope on final prices is 0.036 with a standard error of 0.001, against standard errors of 0.006 to 0.010 on the ten days before.

Final trades are 27% of the standard sample in the earlier period and 32% in the later one. A slope computed on that sample is therefore partly a statement about the size of the price grid.

### 5.3 The first day

We drew 5,000 contracts from each period at random, in proportion to each category, from those that had traded within 24 hours of opening. For each we took the last hourly record of the bid and the ask in that time, and the midpoint of the two. Among contracts quoted on both sides, the last trade in the later period stood at or above the ask in 55% of cases and at or below the bid in 26%. In the earlier period the shares are 35% and 30%. The median spread is 3 to 4 cents and the mean 7 to 8.

**Table 4. Last trades and quoted midpoints, 24 hours after opening**

| Contracts | Period | Number | ψ, last trade | ψ, midpoint | Difference |
|-----------------------------|--------|--------|-----------------------|-----------------------|----------------------|
| Bid and ask both present | before | 3,706 | −0.050 [−0.093, −0.005] | −0.031 [−0.071, 0.013] | +0.019 [0.002, 0.038] |
| Bid and ask both present | after | 3,934 | −0.039 [−0.077, 0.002] | +0.019 [−0.021, 0.057] | +0.057 [0.038, 0.074] |
| Spread at most 10c | before | 3,166 | −0.013 [−0.062, 0.031] | −0.016 [−0.063, 0.028] | −0.002 [−0.012, 0.007] |
| Spread at most 10c | after | 3,387 | +0.011 [−0.027, 0.048] | +0.021 [−0.019, 0.059] | +0.010 [−0.003, 0.023] |
| All, one-sided books included | before | 5,000 | −0.028 [−0.060, 0.003] | −0.030 [−0.060, −0.001] | −0.003 [−0.017, 0.012] |
| All, one-sided books included | after | 5,000 | −0.043 [−0.071, −0.013] | +0.005 [−0.023, 0.034] | +0.048 [0.032, 0.066] |

*The same contracts in both columns. A one-sided book has a bid or an ask missing, and its midpoint is not a price in the usual sense.*

In the later period the midpoint removes the negative slope. On contracts quoted on both sides the slope moves from −0.039 to +0.019, and the difference of +0.057 [0.038, 0.074] is well clear of zero. Where the spread is at most 10 cents, last trades show no negative slope either, which points to wide markets as the source. The midpoint varies less than the last trade, by 3.6% in the earlier period and 8.5% in the later one, and Section 4.4 says the slope should rise by about those proportions. It rises by less, +0.019 and +0.057, so the error is not purely random, but the direction and the order of magnitude are right.

For the earlier period the question stays open. The midpoint raises the slope by +0.019 [0.002, 0.038] but leaves it at −0.031 [−0.071, 0.013], and when one-sided books are included it makes no difference. What remains could be noise that a midpoint does not remove, beliefs, or the volume filter discussed in Section 8.

### 5.4 What is left

At 24 hours after opening, quoted midpoints show no favorite–longshot bias distinguishable from zero in either period. The intervals are about ±0.04 wide, so a bias as large as the +0.025 of the standard sample could be missed. What can be said is that the evidence for a favorite–longshot bias in our data comes from last trades counted back from the close. Part of that is mechanical, but not all of it: without the final trade, the earlier slope is still +0.021.

## 6. Results: which mix

### 6.1 The venue changed what it lists

**Table 5. Categories in the standard sample**

| Category | Share before | Share after | ψ before | ψ after | Events, before / after |
|----------------------|------------|-----------|--------|--------|----------------------|
| Sports | 4.3% | 57.3% | +0.074 | +0.002 | 354 / 73,499 |
| Mentions | 1.9% | 9.6% | +0.033 | +0.021 | 37 / 1,808 |
| Entertainment | 17.0% | 8.4% | +0.011 | 0.000 | 1,005 / 3,081 |
| Climate and Weather | 23.5% | 7.1% | +0.024 | +0.028 | 4,673 / 7,991 |
| Exotics | 0.0% | 4.4% | — | +0.002 | 0 / 18,338 |
| Politics | 12.7% | 3.2% | +0.027 | +0.049 | 721 / 1,226 |
| Economics | 18.5% | 2.6% | +0.026 | +0.023 | 959 / 690 |
| Elections | 0.7% | 2.5% | +0.041 | +0.023 | 53 / 885 |
| Commodities | 0.4% | 1.5% | −0.075 | +0.010 | 82 / 449 |
| Crypto | 0.5% | 1.2% | +0.118 | −0.002 | 48 / 686 |
| Financials | 16.3% | 1.1% | +0.020 | +0.041 | 1,388 / 567 |
| Science and Technology | 1.4% | 0.9% | +0.037 | +0.075 | 73 / 259 |
| Health | 1.8% | 0.0% | +0.026 | +0.063 | 405 / 19 |

*Share of prices. Categories with at least 1% in either period.*

Sports went from 4.3% to 57.3% of prices, and from 3.5% to 65.2% of contracts. In calendar 2024 the sample contains a single sports contract. Weather, financial and economic contracts, 58% of prices in the earlier period, fell to 11%.

The clock changes the mix as well. A long-lived contract supplies up to eleven prices to the standard sample and one to the others, and a contract that had not traded supplies none. Weather contracts, which are short-lived, are 23.5% of earlier prices in the standard sample, 52.8% at 24 hours after opening and 2.4% at 72 hours. Choosing a clock is also choosing a mix.

### 6.2 The composition share is not identified

In the standard sample the slope fell by 0.024 [0.010, 0.036]. Categories that exist only in the later period account for 0.003 of the fall. Table 6 splits the rest.

**Table 6. Two ways to split the change of −0.021 in categories present in both periods**

| | Composition | Within categories |
|---------------------------------------------|-----------------------|-----------------------|
| Mix changes at the slopes seen **after** May 2025 | −0.018 [−0.027, −0.007] | −0.002 [−0.019, 0.012] |
| Mix changes at the slopes seen **before** | +0.025 [0.004, 0.046] | −0.045 [−0.068, −0.024] |

At the later period's slopes, nearly all of the fall is composition and little changed within categories. At the earlier period's slopes, the new mix raised the slope and categories changed by more than the total. The reason is sports, whose slope was +0.074 when it was small and +0.002 when it was large. The two composition effects have opposite signs, and both intervals exclude zero. The same holds when small categories are dropped (Table C3). By the rule in Section 4.5, no share can be quoted.

An earlier draft did quote one. It added a within-category term and a composition term, left out the interaction between them, and took the sum of the two as the total. The total was never measured. It appeared to be a rise of 0.068, and the measured total is a fall of 0.024. We give no replacement for that share, because none exists.

### 6.3 Did the bias persist?

Bürgi, Deng and Whelan (2026) ask whether the biases they report will persist now that they are public. Table 7 asks a simpler question, whether the slope is the same after May 2025 as before it, and holds the mix at the earlier period's shares.

**Table 7. One question, seven clocks**

| Clock | ψ before May 2025 | ψ after, all contracts | ψ after, at the earlier mix | Change at the earlier mix | Read literally |
|------------------------------------|-----------------------|----------------------|---------------------------|-------------------------|--------------|
| Standard sample | +0.025 [0.013, 0.037] | +0.002 | +0.023 [0.012, 0.033] | −0.002 [−0.019, 0.012] | persisted |
| Prior days 1–10 | +0.021 [0.004, 0.037] | −0.024 | +0.024 [0.013, 0.034] | +0.003 [−0.016, 0.024] | persisted |
| 24h before close | +0.011 [−0.001, 0.023] | −0.037 | +0.029 [0.021, 0.037] | +0.019 [0.004, 0.032] | strengthened |
| 24h before scheduled end, still open | −0.030 [−0.044, −0.016] | −0.044 | +0.017 [0.003, 0.031] | +0.047 [0.028, 0.069] | appeared |
| 24h before scheduled end, all | −0.010 [−0.022, 0.001] | −0.021 | +0.021 [0.013, 0.028] | +0.031 [0.017, 0.045] | appeared |
| 72h after open | −0.010 [−0.036, 0.014] | −0.048 | −0.036 [−0.076, −0.004] | −0.026 [−0.074, 0.016] | never there |
| 24h after open | −0.028 [−0.043, −0.014] | −0.052 | −0.014 [−0.033, 0.002] | +0.014 [−0.011, 0.036] | never there |

*The last column is what a study using only that clock would report. It is not a finding of this paper. In the second and third rows the 59,369 contracts with a recovered category are treated as a category of their own.*

A study that used the standard sample would report that the bias persisted unchanged, as Gatto (2026) does for three categories. A study that used prices 24 hours before the close would find that it strengthened, and his estimates for that moment rise too, although his two samples do not hold the mix fixed; one that counted from the scheduled end, that it appeared; one that counted from the opening, that there was none to begin with. A study that did not hold the mix fixed would find, on the standard sample, that it all but disappeared. We make none of these statements. For the first we had fixed a rule in advance: it would have to hold 24 hours after opening as well. It does not.

### 6.4 Sports

One movement appears under every clock. The slope in sports is lower after May 2025, by between 0.072 and 0.143, and the interval for the change excludes zero under all seven clocks and with a second price that averages the last trade on each side (Table C2). It passed the rule we set for it.

The finding has two limits. The earlier period holds only 198 to 354 sports events, depending on the clock, nearly all from the first months after launch. And the level after May 2025 is not established. Last trades give a negative slope on every clock other than the standard sample, but quoted midpoints 24 hours after opening give +0.001 [−0.055, 0.055]. We conclude that the steep slope of the first months was gone afterwards, and we do not conclude that it reversed.

## 7. Application: the 2025 maker fee

### 7.1 What the fee was

In 2025 Kalshi began to charge makers, the traders whose resting orders provide liquidity. The change is usually described as if it applied to the whole exchange. We collected sixteen dated copies of Kalshi's fee schedule, from July 2021 to February 2026, and fee data for all 12,231 series. They show something narrower. From 13 May 2025 the fee applied to a printed list of 29 series. Later versions of the list had 39, 48, 101 and, from 17 September 2025, 111 series. Under the first two lists, up to 7 July, the fee reached 8.0% of the markets that pass our volume and duration filters, and 61% of their volume. Up to 17 September the shares are 14.4% and 66%. At first it was 0.25 cents per contract, rounded up to the next cent on each order. It became proportional to *P*(1 − *P*) on 8 July 2025. From October 2025 the document no longer prints the list, so membership after that date is bounded rather than observed: 103 series appear at both ends of the gap and 138 at either end. From 17 September 2025 on, we count only the 103 as charged.

A dummy for one date is the wrong tool for a treatment of this shape. The staggered list offers a better one, since charged and uncharged series trade in the same months.

### 7.2 Design

We estimate

$$ Y-P = \sum_m (\alpha_m + \psi_m P)\,D_m + (\alpha_E + \delta_E P)\,E + (\alpha_F + \delta P)\,F + \varepsilon , $$

where $D_m$ are calendar months, *E* marks prices from series that were charged at some point, and *F* marks prices of contracts whose series was charged on the day they closed. The coefficient δ is the effect of the fee on the slope. It is identified within a month, from the difference between charged and uncharged series, after $\delta_E$ has taken out the difference that existed when the charged series were not being charged. This regression was fixed on 28 July 2026, before any estimate for the later period existed.

The plan specified a second fit beside it. Under staggered adoption, series charged early can end up serving as controls for series charged late. To rule that out, the second fit kept only charged prices and prices of series that were never charged, and the plan said that it would be the one reported if the two disagreed. An earlier draft reported it as a difference-in-differences. It is not one. Dropping the prices that charged series had before the fee also drops the baseline, so that *E* and *F* become the same variable. What remains is the difference in slope between charged and never-charged series in the same months, and any permanent difference between the two groups is counted as an effect of the fee. We now call it the *within-month contrast* and do not interpret it as an effect.

Kalshi did not choose series at random. It charged some of the most heavily traded ones. Permanent differences are therefore to be expected, and the assumption that charged and uncharged slopes would have moved together needs support.

### 7.3 Estimates

**Table 8. The maker fee and the slope**

| Estimator and prices | δ | Charged / other prices |
|----------------------------------------------|----------------------|----------------------|
| **Difference-in-differences**, standard sample | +0.015 [−0.011, 0.040] | 148,646 / 1,181,799 |
| **Difference-in-differences**, prior days 1–10 | +0.029 [−0.007, 0.066] | 118,099 / 787,700 |
| **Difference-in-differences**, 24h after open | +0.014 [−0.046, 0.074] | 20,016 / 254,051 |
| **Difference-in-differences**, 24h before scheduled end, still open | +0.004 [−0.034, 0.041] | 24,097 / 223,275 |
| Event-study average, standard sample | 0.000 [−0.045, 0.044] | same prices |
| Within-month contrast, standard sample | +0.002 [−0.010, 0.014] | 148,646 / 1,156,051 |
| Within-month contrast, prior days 1–10 | +0.016 [−0.005, 0.036] | 118,099 / 766,673 |
| Within-month contrast, 24h after open | +0.008 [−0.014, 0.029] | 20,016 / 251,805 |
| Within-month contrast, 24h before scheduled end, still open | +0.024 [0.004, 0.045] | 24,097 / 219,480 |

*Last trades. The event-study average is the mean of the monthly estimates after the first charge minus the mean before it, with the reference month counted as zero.*

With the baseline kept, the interval includes zero under each of the four clocks. The estimates run from +0.004 to +0.029. All four intervals include a rise as large as the bias in the standard sample, and the last two also include a fall of that size. The event study gives an average of 0.000 with an interval of ±0.044. We conclude that this design does not show whether the maker fee changed the slope. Before computing the last three estimates we had fixed a rule: an effect would be claimed only if all four intervals excluded zero with the same sign.

The within-month contrast shows how the earlier, more confident answer arose. On the standard sample it is +0.002 [−0.010, 0.014], which looks like a precise zero. It is close to the sum of two parts. While they were not being charged, the charged series had a slope lower by 0.013 than the others, and the estimated effect of the fee is +0.015. Neither part is distinguishable from zero on its own, and together they nearly cancel. The opposite happens 24 hours before the scheduled end. There the contrast is +0.024 [0.004, 0.045], the only one that excludes zero. Most of it is the difference that existed without the fee, +0.021, and not the estimated effect, +0.004. Before computing that contrast we had written down that "no detectable effect" would stand only if its interval contained zero. By that rule the statement failed, on a quantity that we no longer read as an effect.

The difference-in-differences estimate has a weakness that is close to the subject of this paper. One term, $\delta_E$, stands for the baseline of 98 series, and the charged group is not the same before and after. Only 42 of the 98 have prices from before their first charge. They supply 89% of the charged prices, but in other proportions: four series on economic releases are 30% of the prices before the fee and 4% of those after it. That change of mix is inside the estimate.

Figure 2 shows the estimates by month from each series' first charge.

![**Figure 2. The slope around the first maker fee.** Difference between charged and never-charged series by month, relative to the month before the fee. Bars are 95% intervals. Standard sample.](figures/figure2.png)

The five estimates before the fee, the first of which pools everything six or more months earlier, are jointly indistinguishable from the reference month (p = 0.66). This is consistent with parallel trends. With standard errors of 0.029 to 0.087 it could hardly have been otherwise, and in the sense of Roth (2022) the test is weak support. The ten estimates from the first month of the fee on, the last of which pools everything from the ninth month, are jointly different from the reference month (p = 0.006), and an earlier draft read that as a temporary reduction. We do not. The reference month is a high one. Averaged over all months, the estimates are −0.030 before the fee and −0.030 after it.

## 8. Discussion

### 8.1 What to report

The problems above are cheap to disclose and mostly cheap to avoid. For a study of bias on a venue like this one, we suggest the following.

1. **State the clock, and whether the outcome can move it.** Use at least one clock fixed when the contract is listed or by a schedule. If the sign differs between clocks, that is a result to report.
2. **Use quoted midpoints where they exist.** Where they do not, report how often the last trade stands at the bid or the ask, and give the slope for contracts with narrow spreads.
3. **Separate prices at the edge of the grid.** Report the share of prices within two cents of 0 or 100 and the slope without them. Compare the slope with 2*c*/(1 − 2*c*) for a grid of size *c*.
4. **Measure the total before splitting it, and split it both ways.** Give a composition share only if both ways agree on its sign.
5. **For a before-and-after claim, vary all of these together.** A claim that holds for one clock and one mix is a claim about that clock and that mix.

### 8.2 Limitations

*The volume filter looks ahead.* Like the studies we follow, we keep contracts by the volume they reached over their whole life, which is not known when the price is read. A longshot that wins attracts trading that one that loses does not. PDiTO (2026) reports that a floor of $10,000 lowers a related slope on Kalshi from 1.06 to 0.72, where 1 means no bias. That is the direction of a negative ψ, and the slope that remains in our earlier period may come from it. We did not test this.

*Quotes cover one clock and a sample.* We have midpoints 24 hours after opening for 10,000 contracts. The sports, fee and mix results rest on last trades. If noise changed differently in charged and uncharged series, it would look like an effect of the fee.

*The scheduled end is the last value Kalshi recorded.* A postponed event may have had an earlier one, and in the earlier period the field equals the actual close often enough that, by a rule we had fixed, we treat this clock as another one set by the close.

*Many intervals, no correction.* The comparison of clocks is exploratory in the sense that it was designed after the first results were known. Its purpose is to show how far estimates move, and we do not single out any of them as the right one.

*One venue.* Kalshi's growth in sports is unusually fast. How much the clock and the mix matter elsewhere is an empirical question.

## 9. Conclusion

On Kalshi, whether prices show a favorite–longshot bias, and whether that bias survived 2025, depends on when the price is read, what kind of price it is and which contracts are pooled. Final trades carry a positive slope, and the price grid creates most of it by itself. Last trades a day after opening carry a negative one, which disappears in the later period when quotes replace them. The arrival of sports changed the pool so much that the contribution of composition does not have a definite sign. And the effect of a maker fee, which a comparison without a baseline had put at zero, turns out to be measured too imprecisely to sign.

None of this shows that the bias documented in earlier work is absent. It shows that the published slopes are statements about a particular kind of price, and that comparisons over time inherit that dependence. The remedy is mostly disclosure. A study that names its price, its moment and its mix, and shows what happens when each is changed, can be compared with others. One that does not can be contradicted by a paper using the same data and the same regression.

---

### Declaration of interest

The author declares no competing financial interest. The author does not trade on Kalshi, holds no positions on the venue studied, and has no financial or personal relationship with the exchange or with the authors of the work discussed.

### Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

### Data and code availability

The collection and analysis code, the archived fee schedules, the category table, the analysis plan with its dated amendments and all result files are public at https://github.com/Vladosyna/kalshi-makers-takers-persistence. The repository contains no code that places orders.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Claude (Anthropic) to draft and revise the manuscript, to write the data-collection and analysis code, and to check calculations. The author reviewed and edited the content as needed and takes full responsibility for the content of the publication.

---

## References

Becker, J. (2026). *The Microstructure of Wealth Transfer in Prediction Markets.* SSRN Working Paper 7217640. https://doi.org/10.2139/ssrn.7217640.

Berg, J.E., Nelson, F.D. & Rietz, T.A. (2008). Prediction market accuracy in the long run. *International Journal of Forecasting*, 24(2), 285–300.

Blinder, A.S. (1973). Wage discrimination: reduced form and structural estimates. *Journal of Human Resources*, 8(4), 436–455.

Blume, M.E. & Stambaugh, R.F. (1983). Biases in computed returns: an application to the size effect. *Journal of Financial Economics*, 12(3), 387–404.

Bürgi, C., Deng, W. & Whelan, K. (2026). *Makers and Takers: The Economics of the Kalshi Prediction Market.* Working paper, January 2026 version. CEPR Discussion Paper 20631; CESifo Working Paper 12122; UCD Working Paper WP2025_19; GWU Working Paper 2026-001. https://www.karlwhelan.com/Papers/Kalshi.pdf. Accessed on 1 January 2027.

Callaway, B. & Sant'Anna, P.H.C. (2021). Difference-in-differences with multiple time periods. *Journal of Econometrics*, 225(2), 200–230.

Cardozo, M. & Rivero-Wildemauwe, J.I. (2026). *The Favorite–Longshot Bias in Prediction Markets: Evidence from Polymarket.* Preprint, arXiv:2609.12878. https://doi.org/10.48550/arXiv.2609.12878.

de Chaisemartin, C. & d'Haultfœuille, X. (2020). Two-way fixed effects estimators with heterogeneous treatment effects. *American Economic Review*, 110(9), 2964–2996.

Gatto, D.V. (2026). *Kalshi's favorite-longshot bias, rebuilt from public data: Bürgi, Deng & Whelan (2026) on Kalshi's public API to October 2026.* Daru Finance, December 2026. https://daru.finance/research-review/burgi-deng-whelan-kalshi. Accessed on 1 January 2027.

Goodman-Bacon, A. (2021). Difference-in-differences with variation in treatment timing. *Journal of Econometrics*, 225(2), 254–277.

Kagan, N. & Baiocchi, R. (2026). *Calibration in Prediction Markets: Theory and Evidence.* Kalshi Research working paper, August 2026, revised October 2026. https://kalshi.com/research/publications/calibration. Accessed on 1 January 2027.

Kampakis, S., Sun, J. & Firoozye, N. (2026). *How Efficient Are Prediction Markets? Evidence from 766 Million Polymarket Trades.* Preprint, arXiv:2612.15568. https://doi.org/10.48550/arXiv.2612.15568.

Kitagawa, E.M. (1955). Components of a difference between two rates. *Journal of the American Statistical Association*, 50(272), 1168–1194.

Le, N.A. (2026). *Decomposing Crowd Wisdom: Domain-Specific Calibration Dynamics in Prediction Markets.* Preprint, arXiv:2602.19520. https://doi.org/10.48550/arXiv.2602.19520.

Mincer, J. & Zarnowitz, V. (1969). The evaluation of economic forecasts. In: J. Mincer (Ed.) *Economic Forecasts and Expectations.* New York: National Bureau of Economic Research, pp. 3–46.

Moshrefi, N. (2026). *Prices, Probabilities, and Parlays: Systematic Bias in Sports Prediction Markets.* Preprint, arXiv:2607.14430. https://doi.org/10.48550/arXiv.2607.14430.

Oaxaca, R. (1973). Male–female wage differentials in urban labor markets. *International Economic Review*, 14(3), 693–709.

Ottaviani, M. & Sørensen, P.N. (2008). The favorite-longshot bias: an overview of the main explanations. In: D.B. Hausch & W.T. Ziemba (Eds.) *Handbook of Sports and Lottery Markets.* Amsterdam: Elsevier, pp. 83–101.

Page, L. & Clemen, R.T. (2013). Do prediction markets produce well-calibrated probability forecasts? *Economic Journal*, 123(568), 491–513.

PDiTO (2026). *pm-calibration* [computer software]. https://github.com/PDiTO/pm-calibration. Accessed on 1 January 2027.

Roll, R. (1984). A simple implicit measure of the effective bid-ask spread in an efficient market. *Journal of Finance*, 39(4), 1127–1139.

Roth, J. (2022). Pretest with caution: event-study estimates after testing for parallel trends. *American Economic Review: Insights*, 4(3), 305–322.

Shah, D. (2026). *Why the Last Trade Is the Wrong Price: Measuring Favorite-Longshot Bias on Kalshi.* SSRN Working Paper 7658058. https://doi.org/10.2139/ssrn.7658058.

Simpson, E.H. (1951). The interpretation of interaction in contingency tables. *Journal of the Royal Statistical Society, Series B*, 13(2), 238–241.

Snowberg, E. & Wolfers, J. (2010). Explaining the favorite–long shot bias: is it risk-love or misperceptions? *Journal of Political Economy*, 118(4), 723–746.

Sun, L. & Abraham, S. (2021). Estimating dynamic treatment effects in event studies with heterogeneous treatment effects. *Journal of Econometrics*, 225(2), 175–199.

Thaler, R.H. & Ziemba, W.T. (1988). Anomalies: parimutuel betting markets: racetracks and lotteries. *Journal of Economic Perspectives*, 2(2), 161–174.

---

## Appendix A. What was fixed in advance, and what happened

The analysis plan and its amendments are in the repository with their commit dates. Table A1 separates what was specified before any estimate for the later period existed from what was added once results were known. For the December additions, the specification and the rule for reading it were committed before the numbers they govern were computed, and from Addendum 8 on they were also published first. The event study is an exception: it was recorded after it had been run.

**Table A1. Order of the analyses**

| Date (2026) | Step | Status |
|-----------|----------------------------------------------|----------------------------------------------|
| 28 July | Sample, regression, both fee fits, publication contrast, maker margin | before any later-period estimate |
| 27 August | Event study (Addendum 6) | after the fee estimate; recorded after it was run |
| 26 December | Decomposition recomputed after the error was found (Addendum 7) | after all of the above |
| 26 December | Series recovered; clocks counted from the opening (Addendum 8) | after the recomputation |
| 26 December | Clocks counted from the scheduled end; two-sided and quoted prices (Addendum 9) | after the second pass; declared the last |
| 26 December | Second fee fit found to lack a baseline and renamed; difference-in-differences computed on three further clocks (Addendum 10) | while writing this version |

**Table A2. Rules fixed before the December results, and their outcome**

| Statement | Condition | Outcome |
|---------------------------------------|----------------------------------------------|----------------------------------------------|
| A composition share may be quoted | Both orderings give the same sign | **Failed.** None quoted |
| A slope 24 hours before the scheduled end differs from zero | The intervals of both versions of the clock exclude zero | **Failed** before May 2025, met after |
| "The bias persisted in the earlier mix" | Holds in the standard sample, with recovered categories, and 24 hours after opening | **Failed** at 24 hours after opening |
| "The bias reversed" | Negative slope 24 hours after opening, interval excluding zero | Met by the letter in the later period. Not used, because the earlier period is negative too |
| "The negative slope is noise" | Two-sided price removes it, with a difference excluding zero | Met by the letter in both periods 24 hours after opening, and before May 2025 also 24 hours before the scheduled end. Used only for the later period, because quotes do not confirm it for the earlier one |
| "The slope in sports fell" | Interval below zero 24 hours before the scheduled end and with the two-sided price 24 hours after opening; negative for all contracts before the scheduled end | **Met** |
| "No detectable effect of the fee" | Within-month contrast 24 hours before the scheduled end contains zero | **Failed**. The contrast has no baseline and is no longer read as an effect (Section 7.2) |
| The fee had an effect | Difference-in-differences excludes zero with the same sign on four clocks | **Failed** |
| The publication contrast is a finding | Below zero on three further clocks | **Failed** |

*The two-sided price.* Addendum 9 introduced a price meant to remove the bounce: the average of the last trade with a YES taker and the last with a NO taker. It has a flaw that we noticed after computing it and recorded before analyzing any quotes. It averages an older and a newer price. If both are calibrated and the price moved by an amount of variance *s* between them, the slope on their average is (*s*/4)/Var(average), which is positive with no bias in either. Its slopes, +0.019 in the earlier period and +0.027 in the later one at 24 hours after opening, are within what this would produce at most (+0.040 and +0.037). We therefore do not read them as evidence of a favorite–longshot bias, and we rely on quotes.

## Appendix B. Specified quantities not used in the argument

**Maker returns.** Makers' advantage over takers at prices of 50 cents or more is +2.40% before fees in the later period, over 202,725,609 maker and 167,925,545 taker sides. It is +4.37% net of the fees in force at the time and +4.54% under the schedule in force before 2025. Across a grid of maker rates from zero to 0.02625 it falls from +4.54% to +4.29% and stays positive throughout.

**A single break at the fee date.** The plan's first estimator applied one step at the start of May 2025 to all contracts, weighted by the 2024 mix. It gives +0.040 [0.007, 0.073]. We do not use it, because most contracts were never charged and because one category that has nearly vanished, financials, contributes more than the whole estimate.

**Publication.** The same estimator at 8 September 2025, when Bürgi, Deng and Whelan's paper first appeared, gives the values in Table B1. The repair of the series moved the upper end of the interval from +0.001 to −0.001. By the letter of the plan that turns "indeterminate" into "vanished" and calls for a separate paper. We report both labels and did not act on the second. The result rests on financials, which carry 30% of the weight and have 51 events between the two dates, and it does not hold on the other clocks.

**Table B1. Contrast at the publication date**

| Prices | Contrast | ψ before May 2025, same prices |
|------------------------------------|-----------------------|------------------------------|
| Standard sample, before the repair | −0.031 [−0.064, 0.001] | +0.025 |
| Standard sample, after the repair | −0.035 [−0.069, −0.001] | +0.025 |
| Prior days 1–10 | −0.033 [−0.085, 0.020] | +0.021 |
| 24h after open | −0.246 [−0.318, −0.175] | −0.028 |
| 24h before scheduled end, still open | −0.029 [−0.064, 0.007] | −0.030 |

*Each category has its own regression with errors clustered by event, or a wild cluster bootstrap where it has fewer than 50 events. The contrast combines them as independent estimates.*

**Table B2. The fee, by month from the first charge**

| Month | Estimate | 95% interval |
|--------------|---------|----------------|
| −6 and earlier | −0.043 | [−0.099, 0.013] |
| −5 | −0.019 | [−0.141, 0.104] |
| −4 | −0.098 | [−0.269, 0.074] |
| −3 | +0.002 | [−0.123, 0.126] |
| −2 | −0.024 | [−0.104, 0.057] |
| −1 | reference | |
| 0 | −0.009 | [−0.060, 0.041] |
| +1 | +0.018 | [−0.036, 0.072] |
| +2 | −0.012 | [−0.069, 0.045] |
| +3 | −0.077 | [−0.144, −0.010] |
| +4 | −0.082 | [−0.149, −0.015] |
| +5 | −0.046 | [−0.118, 0.026] |
| +6 | −0.021 | [−0.071, 0.029] |
| +7 | −0.055 | [−0.123, 0.013] |
| +8 | −0.025 | [−0.075, 0.025] |
| +9 and later | +0.006 | [−0.041, 0.053] |

*Relative to the month before the fee. Standard sample; all prices of charged series are kept, and never-charged series fix the calendar path. Joint tests: before, χ²(5) = 3.24, p = 0.66; after, χ²(10) = 24.46, p = 0.006.*

**Control venue.** The plan also proposed Polymarket as a check on common trends around the publication date. Since we claim no publication effect, we do not use it.

## Appendix C. Additional tables

**Table C1. The slope by clock (Figure 1, panel A)**

| Clock | Prices, before / after | Before May 2025 | After | Change |
|------------------------------------|----------------------|-----------------------|-----------------------|-----------------------|
| Standard sample | 124,732 / 1,205,713 | +0.025 [0.013, 0.037] | +0.002 [−0.001, 0.004] | −0.024 [−0.036, −0.010] |
| Prior days 1–10 | 91,510 / 814,289 | +0.021 [0.004, 0.037] | −0.024 [−0.030, −0.019] | −0.046 [−0.063, −0.028] |
| 24h before close | 27,721 / 266,479 | +0.011 [−0.001, 0.023] | −0.037 [−0.043, −0.032] | −0.048 [−0.062, −0.035] |
| 24h before scheduled end, still open | 24,331 / 223,041 | −0.030 [−0.044, −0.016] | −0.044 [−0.050, −0.039] | −0.014 [−0.030, 0.001] |
| 24h before scheduled end, all | 27,131 / 270,313 | −0.010 [−0.022, 0.001] | −0.021 [−0.025, −0.017] | −0.011 [−0.022, 0.002] |
| 72h after open | 9,479 / 116,770 | −0.010 [−0.036, 0.014] | −0.048 [−0.056, −0.041] | −0.038 [−0.064, −0.011] |
| 24h after open | 26,444 / 247,623 | −0.028 [−0.043, −0.014] | −0.052 [−0.058, −0.047] | −0.024 [−0.039, −0.008] |

**Table C2. The slope in sports**

| Clock and price | Before May 2025 | After | Change | Events before |
|----------------------------------------------|----------------------|-----------------------|-----------------------|-------------|
| Standard sample | +0.074 [0.041, 0.109] | +0.002 [−0.001, 0.006] | −0.072 [−0.106, −0.039] | 354 |
| Prior days 1–10 | +0.104 [0.050, 0.156] | −0.040 [−0.049, −0.030] | −0.143 [−0.196, −0.090] | 321 |
| 24h before close | +0.056 [−0.004, 0.109] | −0.034 [−0.042, −0.026] | −0.090 [−0.145, −0.034] | 332 |
| 24h before scheduled end, still open | +0.066 [0.012, 0.127] | −0.046 [−0.055, −0.037] | −0.111 [−0.172, −0.054] | 283 |
| 24h before scheduled end, all | +0.061 [0.015, 0.109] | −0.026 [−0.033, −0.018] | −0.087 [−0.134, −0.040] | 294 |
| 72h after open | +0.070 [0.007, 0.137] | −0.038 [−0.048, −0.027] | −0.108 [−0.173, −0.043] | 198 |
| 24h after open | +0.039 [−0.030, 0.103] | −0.047 [−0.056, −0.039] | −0.086 [−0.150, −0.017] | 314 |
| 24h after open, two-sided price | +0.116 [0.034, 0.202] | +0.021 [0.012, 0.031] | −0.094 [−0.178, −0.012] | 230 |
| 24h before scheduled end, still open, two-sided price | +0.141 [0.087, 0.200] | +0.022 [0.009, 0.033] | −0.119 [−0.180, −0.063] | 239 |

*Intervals from the event bootstrap. The first three rows leave out 25,316 sports contracts whose category was recovered; with them the change in the first row is −0.073. The two-sided price is described in Appendix A.*

**Table C3. The decomposition under other specifications**

| Specification | Change, all contracts | Composition / within, slopes after | Composition / within, slopes before |
|-------------------------------------|-----------------------|----------------------------------|-----------------------------------|
| Recovered categories (main text) | −0.024 [−0.036, −0.010] | −0.018 / −0.002 | +0.025 / −0.045 |
| Unrecovered contracts as one category | −0.024 [−0.036, −0.010] | −0.020 / 0.000 | +0.025 / −0.045 |
| Categories under 50 events dropped | −0.016 [−0.028, −0.003] | −0.018 / +0.002 | +0.030 / −0.046 |
| Earlier period is 2024 only | −0.037 [−0.053, −0.021] | −0.017 / −0.014 | not usable |
| Prior days 1–10 | −0.046 [−0.063, −0.028] | −0.040 / +0.003 | +0.034 / −0.072 |
| 24h before close | −0.048 [−0.062, −0.035] | −0.045 / +0.019 | +0.016 / −0.043 |

*Each cell gives the composition effect and the change within categories, for categories present in both periods. For 2024 the split at the earlier slopes is not usable, because that year has one sports contract. The last two rows treat the contracts whose category was recovered as a category of their own.*
