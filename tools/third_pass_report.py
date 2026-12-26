"""Render reports/r2/third_pass.md from the merged JSON (tools/run_third_pass.py).

Every number comes from the JSON or from a stored artifact, and the reading rules of
Addendum 9 are evaluated here in code. The sentences around them were written after
reading the numbers: check them if an input ever changes.
"""

from __future__ import annotations

from second_pass_report import did, est, excludes_zero, num, pct

THREE_CLOCKS = ("no_day_0", "open_24h", "s1")
PERIODS = {"pre": "PRE", "post": "POST", "sports_pre": "Sports PRE", "sports_post": "Sports POST"}


def negative(v: dict) -> bool:
    return v["ci_hi"] < 0


def noise_rule(block: dict, period: str) -> str:
    """Reading rule 2, for one clock and one period."""
    last, two, diff = block["last"][period], block["two_sided"][period], block["difference"][period]
    if not negative(last):
        return "does not apply"
    if negative(two):
        return "**not noise**"
    return "**noise**" if diff["ci_lo"] > 0 else "not resolved"


def rules(new: dict) -> dict:
    s1, s2 = new["sports"]["s1"]["change"], new["sports"]["s2"]["change"]
    two = new["two_sided"]["open_24h"]
    change_two = two["two_sided"]["sports"]["change"]
    pub = new["publication"]
    checks = new["field_check"]
    return {
        "noise": {(c, p): noise_rule(b, p) for c, b in new["two_sided"].items() for p in ("pre", "post")},
        "sports_fell": negative(s1) and negative(change_two) and s2["point"] < 0,
        "fee_stands": not excludes_zero(did(new["did_s1"])),
        "publication_confirmed": all(pub[k]["ci_hi"] < 0 for k in THREE_CLOCKS),
        "field_rewritten": any(checks[p][k]["share_equal_to_close"] > 0.05 for p in checks
                               for k in ("closed_on_an_odd_second", "closed_24h_before_latest")),
        "same_sign": {k: new["scheduled"]["s1"]["estimates"][k]["point"] * new["scheduled"]["s2"]["estimates"][k]["point"] > 0
                      for k in ("psi_pre", "psi_post", "A", "psi_post_premix", "W1")},
    }


def main_table(new: dict, old: dict) -> str:
    specs, b1 = old["decomposition_v2"]["specs"], old["second_pass"]["b1"]
    two, q = new["two_sided"], new["quotes"]["both_sides"]
    rows = [
        ("All prices (primary)", "last trade", specs["primary"], new["sports"]["primary"]),
        ("Lookback days 1–10", "last trade", specs["e4a_no_lookback_day_0"], new["sports"]["e4a_no_lookback_day_0"]),
        ("24h before close", "last trade", specs["e4b_24h_before_close"], new["sports"]["e4b_24h_before_close"]),
        ("24h after open", "last trade", b1["open_24h"]["decomposition"], new["sports"]["open_24h"]),
        ("72h after open", "last trade", b1["open_72h"]["decomposition"], new["sports"]["open_72h"]),
        ("**S1**, 24h before scheduled end, still open", "last trade", new["scheduled"]["s1"], new["sports"]["s1"]),
        ("**S2**, the same, closed ones included", "last trade", new["scheduled"]["s2"], new["sports"]["s2"]),
        ("24h after open, both sides traded", "last trade", two["open_24h"]["last"]["decomposition"], two["open_24h"]["last"]["sports"]),
        ("24h after open, both sides traded", "**two-sided**", two["open_24h"]["two_sided"]["decomposition"], two["open_24h"]["two_sided"]["sports"]),
        ("S1, both sides traded", "last trade", two["s1"]["last"]["decomposition"], two["s1"]["last"]["sports"]),
        ("S1, both sides traded", "**two-sided**", two["s1"]["two_sided"]["decomposition"], two["s1"]["two_sided"]["sports"]),
        ("24h after open, quote sample", "last trade", q["last"]["decomposition"], q["last"]["sports"]),
        ("24h after open, quote sample", "**quote midpoint**", q["midpoint"]["decomposition"], q["midpoint"]["sports"]),
    ]
    cols = ("psi_pre", "psi_post", "A", "psi_post_premix", "W1")
    return "\n".join(
        f"| {clock} | {price} | " + " | ".join(est(d["estimates"][k], d=3) for k in cols)
        + f" | {est(s['sports_pre'], d=3)} | {est(s['sports_post'], d=3)} |" for clock, price, d, s in rows)


def tables(new: dict, old: dict) -> dict[str, str]:
    t = {"main": main_table(new, old)}
    r = rules(new)
    clocks = {"open_24h": "24h after open", "s1": "S1"}

    t["sports"] = "\n".join(
        f"| {label} | " + " | ".join(est(s[k], d=3) for k in ("sports_pre", "sports_may_to_7sep_2025", "sports_from_8sep_2025", "change"))
        + f" | {s['sports_pre']['events']:,} |"
        for label, s in (
            ("All prices, last trade", new["sports"]["primary"]), ("Days 1–10, last trade", new["sports"]["e4a_no_lookback_day_0"]),
            ("24h before close, last trade", new["sports"]["e4b_24h_before_close"]), ("24h after open, last trade", new["sports"]["open_24h"]),
            ("72h after open, last trade", new["sports"]["open_72h"]), ("**S1**, last trade", new["sports"]["s1"]),
            ("S2, last trade", new["sports"]["s2"]),
            ("**24h after open, two-sided**", new["two_sided"]["open_24h"]["two_sided"]["sports"]),
            ("S1, two-sided", new["two_sided"]["s1"]["two_sided"]["sports"])))

    fc = new["field_check"]
    names = {"closed_on_an_odd_second": "closed on a second other than :00", "closed_24h_before_latest": "closed over 24h before latest expiration",
             "all": "all"}
    t["field"] = "\n".join(
        f"| {p.upper()} | {names[k]} | {v['contracts']:,} | {pct(v['share_equal_to_close'], 2)} | {pct(v['share_equal_to_settlement'], 2)} |"
        for p in fc for k, v in fc[p].items())

    cv = new["coverage"]
    cell = lambda v: f"{v['contracts']:,} ({pct(v['yes_rate'])})"  # noqa: E731
    t["coverage"] = "\n".join(
        f"| {lab} | {cv[p]['contracts']:,} | {cell(cv[p]['s1_used'])} | {cell(cv[p]['s2_not_s1'])} | {cell(cv[p]['opened_after_t_s'])} | "
        f"{cell(cv[p]['no_trade_by_t_s'])} |"
        for p, lab in (("pre", "PRE"), ("post", "POST"), ("pre_sports", "Sports PRE"), ("post_sports", "Sports POST")))

    t["noise"] = "\n".join(
        f"| {lab} | {name} | {b['last'][p]['n'] if p in b['last'] else b['last']['sports'][p]['n']:,} | "
        f"{est(b['last'].get(p) or b['last']['sports'][p])} | {est(b['two_sided'].get(p) or b['two_sided']['sports'][p])} | "
        f"{est(b['difference'][p])} | {r['noise'].get((c, p), '—')} |"
        for c, lab in clocks.items() for b in [new["two_sided"][c]] for p, name in PERIODS.items())
    t["sides"] = "\n".join(
        f"| {lab} | {name} | {b['last']['var_p'][p]:,.0f} | {b['two_sided']['var_p'][p]:,.0f} | {num(s['mean_gap_cents'], 1)}c / {num(s['median_gap_cents'], 1)}c | "
        f"{pct(s['share_gap_negative'], 0)} | {s['median_age_newer_hours']:.1f}h | {s['median_age_older_hours']:.1f}h |"
        for c, lab in clocks.items() for b in [new["two_sided"][c]] for p, name in PERIODS.items() for s in [b["sides"][p]])

    q = new["quotes"]
    sets = {"both_sides": "**Bid and ask both present**", "spread_10c": "Spread at most 10c", "all_quotes": "All quotes, one-sided included"}
    t["quotes"] = "\n".join(
        f"| {lab} | {p.upper()} | {b['last'][p]['n']:,} | {est(b['last'][p])} | {est(b['midpoint'][p])} | {est(b['difference'][p])} |"
        for k, lab in sets.items() for b in [q[k]] for p in ("pre", "post"))
    t["book"] = "\n".join(
        f"| {p.upper()} | {b['median_spread_cents']:.0f}c / {b['mean_spread_cents']:.1f}c | {pct(b['share_last_at_or_above_ask'], 0)} | "
        f"{pct(b['share_last_at_or_below_bid'], 0)} | {b['median_age_last_trade_hours']:.1f}h | {q['both_sides']['last']['var_p'][p]:,.0f} | "
        f"{q['both_sides']['midpoint']['var_p'][p]:,.0f} | {q['distance_to_midpoint_cents'][p]['last']:.1f}c | {q['distance_to_midpoint_cents'][p]['two_sided']:.1f}c |"
        for p, b in q["both_sides"]["book"].items())

    sp = old["second_pass"]
    t["fee"] = "\n".join(
        f"| {lab} | {est(did(v))} | {v['n_treated_obs']:,} | {v['n_control_obs']:,} | {v['n_treated_series']} |"
        for lab, v in (("All prices", sp["did_repaired"]["clean_controls"]), ("Without lookback day 0", sp["did_no_day0"]),
                       ("24h after open", sp["did_open_24h"]), ("**S1**", new["did_s1"])))

    pub0, pub1 = (sp["lock_checks"][k]["delta_bar"]["publication"] for k in ("stored", "repaired"))
    label = lambda v: v["label"] or "none: ψ̄_R1 is not positive"  # noqa: E731
    t["pub"] = "\n".join([
        f"| All prices, before the repair (locked) | {est(pub0, 'delta_bar')} | {num(old['verdict_lock']['psi_bar_r1'])} | {pub0['verdict']} |",
        f"| All prices, after the repair | {est(pub1, 'delta_bar')} | {num(old['verdict_lock']['psi_bar_r1'])} | {pub1['verdict']} |",
        *(f"| {lab} | {est(new['publication'][k], 'delta_bar')} | {num(new['publication'][k]['psi_bar_r1'])} | {label(new['publication'][k])} |"
          for k, lab in (("no_day_0", "**Without day 0**"), ("open_24h", "**24h after open**"), ("s1", "**S1**")))])
    return t


def render(new: dict, old: dict) -> str:
    t, r = tables(new, old), rules(new)
    # The prose below was written for this outcome of the rules. Stop if it changes.
    outcome = (r["fee_stands"], r["sports_fell"], r["publication_confirmed"], r["field_rewritten"],
               [r["noise"][k] for k in (("open_24h", "pre"), ("open_24h", "post"), ("s1", "pre"), ("s1", "post"))])
    if outcome != (False, True, False, True, ["**noise**", "**noise**", "**noise**", "does not apply"]):
        raise SystemExit(f"the reading rules came out differently, rewrite the report: {outcome}")
    s1, s2 = (new["scheduled"][k]["estimates"] for k in ("s1", "s2"))
    fee, sp, fc, cv = did(new["did_s1"]), old["second_pass"], new["field_check"], new["coverage"]
    fees = [did(v)["point"] for v in (sp["did_repaired"]["clean_controls"], sp["did_no_day0"], sp["did_open_24h"], new["did_s1"])]
    two, q, ev, pub = new["two_sided"], new["quotes"], new["event_contrast"], new["publication"]
    o24, main, every, tight, against = two["open_24h"], q["both_sides"], q["all_quotes"], q["spread_10c"], q["two_sided_against_midpoint"]
    sport_two, sports = o24["two_sided"]["sports"], new["sports"]
    b1 = sp["b1"]["open_24h"]["decomposition"]
    fin = {k: pub[k]["categories"]["Financials"] for k in ("all_prices", *THREE_CLOCKS)}
    old_specs = old["decomposition_v2"]["specs"]
    reproduced = max(v["reproduced"] for v in new.values() if isinstance(v, dict) and "reproduced" in v)
    d = est

    return f"""# Third and last pass: a scheduled clock, and a price without bounce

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

**1. The fee result does not pass its rule.** On S1 the within-month contrast is **{d(fee)}**, which excludes zero. So "no
detectable effect" may not be written as it stands. The other three clocks include zero, and the four estimates run from
{num(min(fees))} to {num(max(fees))}. The fee is no longer the one conclusion that holds on every clock.

**2. After May 2025, the negative slope 24 hours after open is noise. Before May 2025 that is not settled.** On quoted
midpoints the POST slope is {d(main["midpoint"]["post"])}, against {d(main["last"]["post"])} from last trades on the same
contracts, a difference of {d(main["difference"]["post"])}. In PRE the midpoint gives {d(main["midpoint"]["pre"])}. The two-sided
price says "noise" in both periods, but it has a flaw (part B) and in PRE the quotes do not back it.

**3. "The slope in Sports fell after May 2025" passes its rule.** The change is {d(sports["s1"]["change"], d=3)} on S1 and
{d(sport_two["change"], d=3)} with the two-sided price 24 hours after open. It is negative with an interval excluding zero on every clock tried.
The negative **level** in POST is another matter. Quotes do not support it: 24 hours after open the midpoint gives
{d(main["midpoint"]["sports"]["sports_post"], d=3)}, against {d(main["last"]["sports"]["sports_post"], d=3)} from last trades.

**4. The publication effect is not a finding.** The interval lies below zero on one of the three clocks. {pct(fin["all_prices"]["weight"], 0)} of the
weight sits on Financials, whose baseline period, May to 7 September 2025, holds {fin["all_prices"]["events_between"]} events. In the estimate behind
"vanished", {num(pub["all_prices"]["delta_bar"])}, that one category contributes {num(fin["all_prices"]["contribution"])}. All the others together add {num(pub["all_prices"]["delta_bar"] - fin["all_prices"]["contribution"])}.

**5. A claim of the second pass is withdrawn.** It said ψ is lower in POST than in PRE on every clock. On S1 the change is
{d(s1["A"])} and on S2 {d(s2["A"])}, both including zero.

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
{t["main"]}

The first five rows restate earlier passes; their Sports intervals are recomputed with the same bootstrap as the rest. Rows
marked "both sides traded" and "quote sample" cover fewer contracts, so they compare with their own partner row and not with
the rows above.

## A. The clock set by the schedule

**It counts as another clock set by the close.** Rule: treat it so if more than 5% of early-closed contracts have
`expected_expiration_time` within a minute of the close.

| Period | Contracts that… | Contracts | Field equals the close | Field equals settlement |
|---|---|---|---|---|
{t["field"]}

The {pct(fc["pre"]["closed_24h_before_latest"]["share_equal_to_close"], 0)} in PRE is over the line, so the rule applies. I do not think the field is
rewritten. My second definition was too wide: it takes in {pct(fc["pre"]["closed_24h_before_latest"]["contracts"] / fc["pre"]["all"]["contracts"], 0)} of PRE contracts, and most of those closed on a
whole minute, as a timetable would, where the two times agree by design. Where an event closed the market, the share is
{pct(fc["pre"]["closed_on_an_odd_second"]["share_equal_to_close"])} and {pct(fc["post"]["closed_on_an_odd_second"]["share_equal_to_close"])}. But the rule was fixed in advance, and S1 does sit
near the close: a median {cv["pre"]["s1_median_hours_to_close"]:.0f} hours before it in PRE and {cv["post"]["s1_median_hours_to_close"]:.0f} in POST. So S1 is not a second independent clock beside
24 hours after open, wherever the rules below use it.

Contracts, with the YES rate in brackets:

| Group | In scope | S1 | In S2 but not S1 | Opened after the clock | No trade by the clock |
|---|---|---|---|---|---|
{t["coverage"]}

**Signs.** S1 and S2 agree on the sign of all five pooled quantities. Distinguishable from zero in both: ψ_POST
(negative), ψ_POST at the PRE mix (positive) and W1 (positive). ψ_PRE is negative in both, but on S2 its interval includes zero.

Addendum 9 expected S1 to land near "24h before close". In PRE it did not: ψ_PRE is {d(s1["psi_pre"], d=3)} on S1 and
{d(old_specs["e4b_24h_before_close"]["estimates"]["psi_pre"], d=3)} there. Two clocks a median nine hours apart, on partly different contracts, disagree on the sign.

## B. Is the negative slope noise?

### B1. The two-sided price

| Clock | Group | Contracts | ψ, last trade | ψ, two-sided | Difference | Rule 2 |
|---|---|---|---|---|---|---|
{t["noise"]}

| Clock | Group | Var(P), last | Var(P), two-sided | Gap, mean / median | Gap below zero | Age of newer trade | Age of older |
|---|---|---|---|---|---|---|---|
{t["sides"]}

Two things limit what this shows.

- **The price has a flaw, so its positive sign is not evidence of bias.** Averaging an older and a newer price gives a positive
  slope even when both are calibrated. At 24 hours after open the push is at most {num(o24["sides"]["pre"]["averaging_push_at_most"])} in PRE and
  {num(o24["sides"]["post"]["averaging_push_at_most"])} in POST, more than the estimates themselves. I missed this in Addendum 9; its note records it.
- **It covers part of the sample, and in POST the part where the problem was small.** Both sides had traded by 24 hours in
  {pct(o24["last"]["pre"]["n"] / b1["n_pre"], 0)} of contracts in PRE and {pct(o24["last"]["post"]["n"] / b1["n_post"], 0)} in POST. On those, ψ_POST from last trades is only
  {num(o24["last"]["post"]["point"], 3)}, against {num(b1["estimates"]["psi_post"]["point"], 3)} on all.

### B2. Quotes

The bid–ask midpoint has neither flaw. {q["sample"]["pre"]["asked"]:,} contracts per period, all with a quote.

| Set | Period | Contracts | ψ, last trade | ψ, midpoint | Difference |
|---|---|---|---|---|---|
{t["quotes"]}

| Period (both sides present) | Spread, median / mean | Last trade at or above ask | At or below bid | Age of last trade | Var(P), last | Var(P), midpoint | Last trade from midpoint | Two-sided from midpoint |
|---|---|---|---|---|---|---|---|---|
{t["book"]}

- **POST: noise.** The difference excludes zero in the main set and on all quotes ({d(every["difference"]["post"])}), and no negative slope is left.
  Where the spread is at most 10c, last trades show none either ({d(tight["last"]["post"])}), which points to wide markets as the source.
- **PRE: not settled.** The midpoint removes {num(main["difference"]["pre"]["point"], 3)} of a slope of {num(main["last"]["pre"]["point"], 3)} in the main set, and nothing on all quotes, where ψ
  stays at {d(every["midpoint"]["pre"])}.
- **The quotes disagree with the two-sided price in PRE.** On the same {against["midpoint"]["pre"]["n"]:,} contracts it lies {d(against["difference"]["pre"])} above the midpoint, the
  direction of its flaw. In POST the two agree ({d(against["difference"]["post"])}).
- **At 24 hours after open, quoted midpoints show no favorite–longshot bias distinguishable from zero in either period** (main
  set). The precision is about ±0.04, so a bias the size of the one counted from the close could be missed.
- In POST {pct(main["book"]["post"]["share_last_at_or_above_ask"], 0)} of last trades were at or above the ask, close to the 52% pm-calibration reports for thin Kalshi markets.

## C. The fee

Within-month contrast (clean controls, no baseline), repaired series, last trades:

| Clock | δ | Treated rows | Control rows | Treated series |
|---|---|---|---|---|
{t["fee"]}

- **How much weight S1 carries.** It is one interval of four that excludes zero, with no correction for having looked four times, and it
  is on a clock that drops contracts partly by outcome. It is also positive: the slope is higher in charged series, not lower.
  These are reasons not to announce an effect. They do not restore "no detectable effect".
- **The event study shows no shift.** Mean post-treatment coefficient minus mean pre-treatment one: **{d(ev)}**
  (means {num(ev["mean_post"])} and {num(ev["mean_pre"])}). The joint test, p = {ev["posttrend_p"]:.4f}, measures every month
  from month −1 alone, which is a high one. This gives no support to "the fee moved the bias for a while", though it tests the average
  and not single months. The interval is wide: it allows ±0.04.

## D. Publication

| Clock | δ̄_pub | ψ̄_R1 on the same prices | Label |
|---|---|---|---|
{t["pub"]}

Financials in the baseline period, May to 7 September 2025:

| Clock | Contracts | Events | Its δ | Its contribution to δ̄_pub |
|---|---|---|---|---|
""" + "\n".join(
        f"| {lab} | {fin[k]['contracts_between']} | {fin[k]['events_between']} | {num(fin[k]['delta'], 3)} ({fin[k]['se']:.3f}) | {num(fin[k]['contribution'])} of {num(pub[k]['delta_bar'])} |"
        for k, lab in (("all_prices", "All prices, after the repair"), ("no_day_0", "Without day 0"), ("open_24h", "24h after open"), ("s1", "S1"))) + f"""

The large value at 24 hours after open is {fin["open_24h"]["contracts_between"]} contracts in {fin["open_24h"]["events_between"]} events, not a market-wide change.

## Sports

| Clock and price | PRE | 1 May – 7 Sep 2025 | From 8 Sep 2025 | Change, PRE to POST | PRE events |
|---|---|---|---|---|---|
{t["sports"]}

PRE rests on {sport_two["sports_pre"]["events"]} to {sports["primary"]["sports_pre"]["events"]} events. The flaw of the two-sided price does not produce the fall: its largest possible push is
greater in POST ({num(o24["sides"]["sports_post"]["averaging_push_at_most"], 3)}) than in PRE ({num(o24["sides"]["sports_pre"]["averaging_push_at_most"], 3)}). The quote sample cannot check the change, because it holds only
{main["midpoint"]["sports"]["sports_pre"]["n"]} PRE Sports contracts.

## What nothing here addresses

- **The volume filter.** The study keeps contracts with at least $1,000 of lifetime volume, which is measured after the price.
  pm-calibration reports that a $10,000 floor alone lowers its Kalshi logistic slope from 1.06 to 0.72, the direction of a negative ψ.
  What is left of the negative slope in PRE may be this, noise, or beliefs. It belongs in the paper as a limitation.
- **Noise in the fee, publication and Sports comparisons.** Parts C and D use last trades. If the bounce changed differently in charged
  and uncharged series, it would show up as an effect.
- **The scheduled time** is the field's last value. A postponed game may have had an earlier one.

## Checks

- Results that restate earlier passes match them: largest difference {reproduced:.0e}. The last trade at 24 hours after open, rebuilt from
  its two sides, falls at the second pass's instant for every contract.
- The taker-side prices are tested against the panel's own lookup, the shared draws against Addendum 7's bootstrap, and the mean
  contrast on data with a planted odd month.
- Reproduce: `python tools/fetch_open_quotes.py`, then `python tools/run_third_pass.py`.
"""
