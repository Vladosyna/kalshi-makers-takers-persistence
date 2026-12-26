"""Render reports/r2/second_pass.md from the merged JSON (tools/run_second_pass.py).

Every number comes from the JSON or from a stored artifact. The sentences around them
were written after reading the numbers: check them if an input ever changes.
"""

from __future__ import annotations

SPORT_WINDOWS = {"pre": "PRE", "may_to_7sep_2025": "1 May – 7 Sep 2025", "from_8sep_2025": "from 8 Sep 2025"}
D_SPECS = {
    "primary": "Primary", "e1_pre_is_2024": "E1, PRE is 2024", "e2_thin_categories_dropped": "E2, thin categories dropped",
    "e3_unmapped_mapped": "E3, unmapped mapped", "e4a_no_lookback_day_0": "E4a, without day 0",
    "e4b_24h_before_close": "E4b, 24h before close",
}


def num(x: float | None, d: int = 4) -> str:
    return "—" if x is None else f"{x:+.{d}f}".replace("-", "−")


def ci(v: dict, d: int = 4) -> str:
    return f"[{num(v['ci_lo'], d)}, {num(v['ci_hi'], d)}]"


def est(v: dict | None, key: str = "point", d: int = 4) -> str:
    return "—" if v is None else f"{num(v[key], d)} {ci(v, d)}"


def pct(x: float | None, d: int = 1) -> str:
    return "—" if x is None else f"{x:.{d}%}"


def did(v: dict) -> dict:
    return {"point": v["delta_did"], "se": v["delta_did_se"], "ci_lo": v["delta_did_ci_lo"], "ci_hi": v["delta_did_ci_hi"]}


def excludes_zero(v: dict) -> bool:
    return v["ci_lo"] > 0 or v["ci_hi"] < 0


def rule_1(rows: dict[str, dict]) -> dict[str, tuple[bool, bool]]:
    """(W1 interval contains zero, W1 interval excludes −ψ_PRE), per specification."""
    out = {}
    for name, e in rows.items():
        w, target = e["W1"], -e["psi_pre"]["point"]
        out[name] = (w["ci_lo"] <= 0 <= w["ci_hi"], not w["ci_lo"] <= target <= w["ci_hi"])
    return out


def tables(new: dict, old: dict) -> dict[str, str]:
    lock, ev0, esc = old["verdict_lock"], old["event_study"], old["escalation_run"]
    t: dict[str, str] = {}

    fits = []
    for k, label in (("twfe", "Two-way fixed effects"), ("clean_controls", "**Clean controls**")):
        a, b = lock["maker_fee_did"][k], new["did_repaired"][k]
        fits.append(f"| {label} | {est(did(a))} | {est(did(b))} | {a['n_treated_obs']:,} → {b['n_treated_obs']:,} | "
                    f"{a['n_control_obs']:,} → {b['n_control_obs']:,} | {a['n_treated_series']} → {b['n_treated_series']} |")
    t["did"] = "\n".join(fits)

    ev1 = new["event_repaired"]
    t["event_joint"] = "\n".join(
        f"| {label} | χ²({ev0[k + '_df']}) = {ev0[k + '_chi2']:.2f}, p = {ev0[k + '_p']:.3f} | "
        f"χ²({ev1[k + '_df']}) = {ev1[k + '_chi2']:.2f}, p = {ev1[k + '_p']:.3f} |"
        for k, label in (("pretrend", "Pre-treatment, jointly zero"), ("posttrend", "Post-treatment, jointly zero")))
    def coef(e: dict, k: str) -> str:
        return f"{num(e['coefficients'][k])} [{num(e['ci_lo'][k])}, {num(e['ci_hi'][k])}]"
    t["event_k"] = "\n".join(f"| {k} | {coef(ev0, k)} | {coef(ev1, k)} |"
                             for k in sorted(ev0["coefficients"], key=int))

    m0, m1 = new["margin"]["stored"], new["margin"]["repaired"]
    t["margin"] = "\n".join(f"| {label} | {m0[k]:+.4%} | {m1[k]:+.4%} |" for k, label in (
        ("layer_a", "Gross"), ("layer_b", "Net of own-era fees"), ("layer_c", "Pre-2025 schedule held constant")))
    t["ribbon"] = "\n".join(f"| {r:.5f} | {a:+.4%} | {b:+.4%} |" for r, a, b in
                            zip(esc["ribbon"]["rates"], m0["ribbon"], m1["ribbon"], strict=True))

    c0, c1 = new["lock_checks"]["stored"], new["lock_checks"]["repaired"]
    def bar(v: dict) -> str:
        return f"{num(v['delta_bar'])} {ci(v)}, {v['verdict']}"
    t["verdicts"] = "\n".join(f"| δ̄_{b} | {bar(c0['delta_bar'][b])} | {bar(c1['delta_bar'][b])} |"
                              for b in ("fee", "publication"))
    t["horizon"] = "\n".join(
        f"| {k} | {num(c0['by_bucket'][k]['delta_bar_fee'])} | {num(c1['by_bucket'][k]['delta_bar_fee'])} | "
        f"{num(c0['by_bucket'][k]['delta_bar_pub'])} | {num(c1['by_bucket'][k]['delta_bar_pub'])} |"
        for k in sorted(c0["by_bucket"], key=int))

    b1 = {k: new["b1"][k]["decomposition"]["estimates"] for k in ("open_24h", "open_72h")}
    v2p = old["decomposition_v2"]["specs"]["primary"]["estimates"]
    labels = {"psi_pre": "ψ_PRE", "psi_post": "ψ_POST", "A": "A", "A_common": "A, common categories",
              "E_post": "E_post, categories only in POST", "C1": "C1", "W1": "W1", "C2": "C2", "W2": "W2",
              "C_mid": "C midpoint", "W_mid": "W midpoint"}
    t["b1"] = "\n".join(f"| {lab} | {est(v2p[k])} | {est(b1['open_24h'][k])} | {est(b1['open_72h'][k])} |"
                        for k, lab in labels.items())
    sports = {"Full panel (Addendum 7)": old["decomposition_v2"]["sports"]["full_panel"],
              "**24h after open**": new["b1"]["open_24h"]["sports"], "72h after open": new["b1"]["open_72h"]["sports"]}
    t["b1_sports"] = "\n".join(f"| {name} | " + " | ".join(est(s[w], "psi", 3) for w in SPORT_WINDOWS) + " |"
                               for name, s in sports.items())
    cover = []
    for ref, h in (("open_24h", "24h"), ("open_72h", "72h")):
        for p in ("pre", "post"):
            c = new["b1"][ref]["coverage"][p]
            cover.append(f"| {h}, {p.upper()} | {c['contracts']:,} | {c['used']:,} ({pct(c['yes_rate_used'])}) | "
                         f"{c['closed_too_soon']:,} ({pct(c['yes_rate_closed_too_soon'])}) | "
                         f"{c['no_trade_yet']:,} ({pct(c['yes_rate_no_trade_yet'])}) |")
    t["b1_coverage"] = "\n".join(cover)
    names = {"open_24h": "24h after open", "24h_before_close": "24h before close",
             "days_1_to_10": "Lookback days 1–10", "day_0": "Day 0, last trade"}
    t["same"] = "\n".join(f"| {lab} | {est(new['same_contracts'][k]['pre'], 'psi')} | {est(new['same_contracts'][k]['post'], 'psi')} |"
                          for k, lab in names.items())

    md = new["metadata"]
    groups = {"pre": "PRE", "post": "POST", "pre_sports": "Sports PRE", "post_sports": "Sports POST"}
    t["b2_shares"] = "\n".join(
        f"| {lab} | {md[g]['contracts']:,} | {pct(md[g]['share_can_close_early'])} | {pct(md[g]['share_closed_early'])} | "
        f"{pct(md[g]['yes_rate_closed_early'])} | {pct(md[g]['yes_rate_rest'])} |" for g, lab in groups.items())
    sets = {"could_not_close_early": "(i) could not close early", "not_closed_early": "(ii) (i) plus did not close early",
            "closed_early": "closed early"}
    t["b2_psi"] = "\n".join(
        f"| {lab} | {name} | {md[g]['psi'][s]['contracts']:,} | {est(md[g]['psi'][s]['with_day_0'], 'psi')} | "
        f"{est(md[g]['psi'][s]['without_day_0'], 'psi')} |" for g, lab in groups.items() for s, name in sets.items())

    cc = new["did_repaired"]["clean_controls"]
    t["c"] = "\n".join(f"| {lab} | {est(did(v))} | {v['n_treated_obs']:,} | {v['n_control_obs']:,} | {v['n_treated_series']} |"
                       for lab, v in (("Part A, all prices", cc), ("Without lookback day 0", new["did_no_day0"]),
                                      ("24h after open", new["did_open_24h"])))

    specs = {name: old["decomposition_v2"]["specs"][k]["estimates"] for k, name in D_SPECS.items()}
    specs |= {"**B1, 24h after open**": b1["open_24h"], "B1, 72h after open": b1["open_72h"]}
    checks = rule_1(specs)
    t["d"] = "\n".join(
        f"| {name} | {est(e['psi_pre'])} | {est(e['W1'])} | {est(e['psi_post_premix'])} | "
        f"{'yes' if checks[name][0] else 'no'} | {'yes' if checks[name][1] else 'no'} |" for name, e in specs.items())

    d0 = new["day0"]
    t["day0"] = "\n".join(
        f"| {p.upper()} | {x['n']:,} | {pct(x['share_extreme'])} | {pct(x['share_of_extreme_agreeing'], 2)} | "
        f"{est(x['all'], 'psi')} | {est(x['extreme'], 'psi')} | {est(x['middle_5_95'], 'psi')} |" for p, x in d0.items())
    cat = new["categories"]
    t["categories"] = "\n".join(
        f"| {c} | " + " | ".join(f"{num(cat[s][c]['psi_pre'], 3)} → {num(cat[s][c]['psi_post'], 3)}; {num(cat[s][c]['change'], 3)} {ci(cat[s][c], 3)}"
                                 for s in ("primary", "e4a_no_lookback_day_0", "b1_open_24h")) + " |"
        for c in cat["primary"])
    return t


def render(new: dict, old: dict) -> str:
    t = tables(new, old)
    clean0, clean1 = did(old["verdict_lock"]["maker_fee_did"]["clean_controls"]), did(new["did_repaired"]["clean_controls"])
    no0, at24 = did(new["did_no_day0"]), did(new["did_open_24h"])
    b1, b72 = (new["b1"][k]["decomposition"]["estimates"] for k in ("open_24h", "open_72h"))
    s24, same, md, d0 = new["b1"]["open_24h"]["sports"], new["same_contracts"], new["metadata"], new["day0"]
    pub0, pub1 = (new["lock_checks"][k]["delta_bar"]["publication"] for k in ("stored", "repaired"))
    pub_days = [k for k, v in sorted(new["lock_checks"]["repaired"]["by_bucket"].items(), key=lambda kv: int(kv[0]))
                if v["delta_bar_pub"] > 0]
    m0, m1 = new["margin"]["stored"], new["margin"]["repaired"]
    ev0, ev1 = old["event_study"], new["event_repaired"]
    occ, occ_s = md["post"]["occurrence"], md["post_sports"]["occurrence"]
    post_psi, d = md["post"]["psi"], est
    # Anything the first paragraph is obliged to say (reading rule 3).
    fee_alarm = excludes_zero(clean1) or any(excludes_zero(x) and x["point"] * clean1["point"] < 0 for x in (no0, at24))
    if fee_alarm:
        raise SystemExit("reading rule 3 fires: rewrite the first paragraph before publishing this report")
    reproduced = max(v["reproduced"] for v in new.values() if isinstance(v, dict) and "reproduced" in v)

    return f"""# Second pass: the missing series, the price clock, and what may be said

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

**The within-month fee contrast stays near zero.** It is not an estimate of the fee's effect (see the correction above). With the lost series repaired, the clean-controls value is **{d(clean1)}**, against
{d(clean0)} before. It is also indistinguishable from zero without day 0 ({d(no0)}) and at 24 hours after
open ({d(at24)}). The same repair moves the event study's joint post-treatment test the other way, from
p = {ev0['posttrend_p']:.3f} to p = {ev1['posttrend_p']:.4f}. That test compares every month with month −1 alone; what it means is taken up in
[Addendum 9](../../docs/analysis_plan.md), part C.

**"The bias persisted in the mix studied before May 2025" may not be written.** It fails at B1, the one check that was
still open. At 24 hours after open there is no favorite–longshot bias to persist: ψ_PRE is {d(b1['psi_pre'])}. The
fixed-mix level, +0.023 to +0.029 when prices are counted from the close, is {d(b1['psi_post_premix'])} on this clock and
{d(b72['psi_post_premix'])} at 72 hours.

**The sign of ψ depends on when the price is taken, in both periods.** On the same contracts, a day after open and at the
last trade, it is {num(same['open_24h']['pre']['psi'], 3)} and {num(same['day_0']['pre']['psi'], 3)} in PRE, and
{num(same['open_24h']['post']['psi'], 3)} and {num(same['day_0']['post']['psi'], 3)} in POST. So "the bias reversed" is
allowed by the letter of rule 2 (pooled POST and both Sports windows are negative at B1), but PRE passes the same test. It
describes the clock, not a change in May 2025, and I would not write it as one.

**Early closing does not explain the negative slopes, and the evidence for that is B1.** Its clock ignores the close, and the
slope is negative there too. *Corrected:* this paragraph used to rest on the slope of contracts that did not close early,
{d(post_psi['not_closed_early']['without_day_0'], 'psi')} in POST. That is not evidence, because Addendum 8 itself says that set is selected on the
outcome. Only {post_psi['could_not_close_early']['contracts']} POST contracts could not close early, so the clean set cannot decide it either.

**The repair changes one locked verdict.** δ̄_publication goes from {d(pub0, 'delta_bar')} ({pub0['verdict']}) to
{d(pub1, 'delta_bar')} (**{pub1['verdict']}**). See part A: by the letter of §5 this triggers escalation, and it is fragile.

**What holds on every clock:** ψ is lower in POST than in PRE. A is negative with an interval excluding zero in all six
Addendum 7 specifications and in both versions of B1 ({d(b1['A'])} at 24 hours). At B1, though, most of that comes from
categories that exist only in POST; on common categories it is {d(b1['A_common'])}.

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
{t['did']}

### Event study

| Joint test | Stored | Repaired |
|---|---|---|
{t['event_joint']}

The parallel-trends check is untouched. The post-treatment test gets stronger, p = {ev0['posttrend_p']:.3f} → {ev1['posttrend_p']:.4f}, with
the same shape (months 3 and 4); only the month 9+ coefficient moves. It remains exploratory, as Addendum 6 says. Coefficients are in the appendix.

### Maker margin at prices ≥50c

| Layer | Stored | Repaired |
|---|---|---|
{t['margin']}

Charged maker sides go from {m0['n_maker_charged']:,} to {m1['n_maker_charged']:,}. Only the net layer moves, by
{num((m1['layer_b'] - m0['layer_b']) * 100, 3)} percentage points, and the ribbon still never crosses zero (appendix).

### Locked verdicts

| | Stored | Repaired |
|---|---|---|
{t['verdicts']}

**The publication verdict flips from "{pub0['verdict']}" to "{pub1['verdict']}"** because the upper end of the interval
moves from {num(pub0['ci_hi'])} to {num(pub1['ci_hi'])}. Three things to weigh before using it:

- By §5 as written, δ̄_pub rejecting zero **triggers the escalation rule**. I did not redetermine escalation; that is
  your decision.
- It fails the plan's own horizon check (§2.6): the sign is positive at lookback days {', '.join(pub_days)}.
- It is counted from the close, and part B shows what that clock does to ψ.

## B1. A clock fixed in advance

One price per contract, at a set time after open. The middle column is B1 in the reading rules.

| Quantity | Addendum 7 primary | **24h after open** | 72h after open |
|---|---|---|---|
{t['b1']}

Sports:

| Prices | {' | '.join(SPORT_WINDOWS.values())} |
|---|---|---|---|
{t['b1_sports']}

Sports in PRE at 24 hours rests on {s24['pre']['n']} contracts in {s24['pre']['events']} events and is not distinguishable from zero.

**Same contracts, different moments** (added after B1, not in Addendum 8). B1 changes the clock and also drops contracts
that had not traded yet. Holding the contracts fixed shows that the clock does it. The first and last rows cover identical
contracts; the middle ones cover those with a price at that moment. For a contract open less than 48 hours, "24h before
close" comes earlier than "24h after open".

| Price taken at | ψ PRE | ψ POST |
|---|---|---|
{t['same']}

**What B1 cannot tell apart.** A price a day after open can be thin or stale. Noise in P alone pushes ψ below zero, because P
appears on both sides of the regression. A negative ψ at B1 may therefore be noise in early prices rather than
overpriced favorites. This was not tested, and it is a reason not to build a headline on B1 either.

**Who is in the sample.** Contracts, with the YES rate in brackets:

| Clock and period | In scope | Used | Closed too soon | No trade yet |
|---|---|---|---|---|
{t['b1_coverage']}

## B2. Early closing

Metadata for {md['pre']['with_metadata'] + md['post']['with_metadata']:,} of
{md['pre']['contracts'] + md['post']['contracts']:,} contracts, so no sample was needed. "Closed early" means more than 24
hours before `expected_expiration_time`.

| Group | Contracts | Can close early | Closed early | YES rate, closed early | YES rate, rest |
|---|---|---|---|---|---|
{t['b2_shares']}

Nearly every contract **can** close early, so the flag separates nothing. In POST, those that did close early resolved YES
less often than the rest, the opposite of the suspected mechanism. In PRE they resolved YES more often, as suspected.

| Group | Contracts that… | Contracts | ψ with day 0 | ψ without day 0 |
|---|---|---|---|---|
{t['b2_psi']}

Set (i) is the only one free of selection on the outcome, and it is too small to decide anything
({post_psi['could_not_close_early']['contracts']} contracts in POST, none in Sports).

**The fields are not overwritten.** Of the contracts that closed at an odd second, which means an event closed them,
`expected_expiration_time` equals the close in 0.1%. Kalshi's documentation confirms the premise: `close_time` "may be moved
earlier if `can_close_early` is true".

## B3. Day-0 trades after the event

**Not answerable from this field.** `occurrence_datetime` exists only for contracts closing in 2026 ({occ['with_field']:,}, or
{pct(occ['share_with_field'])} of POST). It equals the expected expiration in {pct(occ['share_field_equals_expected'], 0)} of them, and
{pct(occ_s['share_field_equals_expected'], 0)} in Sports. Shah finds it exactly 180 minutes after the scheduled start in 600 of 600
MLB markets. It is a scheduled time, not the moment the outcome was known, and it looks like a scheduled end rather than a
start: the median market closes {abs(occ['median_hours_close_after_field']) * 60:.0f} minutes before it. For the record, {pct(occ['share_day0_traded_after'])}
of day-0 prices were traded after it ({pct(occ_s['share_day0_traded_after'])} in Sports).

## Day 0: how much is mechanical

If the outcome is known and the price stands at 1c or 99c, ψ = +0.0204 with no bias at all.

| Period | Prices | ≤2c or ≥98c | Of those, agree with the outcome | ψ, all | ψ, extreme prices | ψ, 5–95c |
|---|---|---|---|---|---|---|
{t['day0']}

**Partly, by the rule fixed in advance.** The extreme prices give {num(d0['post']['extreme']['psi'])}, the mechanical value, and in POST
{pct(d0['post']['share_extreme'] * d0['post']['share_of_extreme_agreeing'])} of day-0 prices are extreme and already right, close to the
90% estimate. But prices of 5–95c have a large positive slope of their own, so the mechanics do not explain all of
{num(d0['post']['all']['psi'])}. Whether that remainder is bias is not settled here: a last trade is itself selected, because
trading stops at different moments in markets heading to YES and to NO.

## C. The fee result on other clocks

Clean controls, repaired series.

| Prices | δ | Treated rows | Control rows | Treated series |
|---|---|---|---|---|
{t['c']}

## D. The fixed-mix result

W1 is the change in ψ at the PRE mix; the level is ψ_POST at the PRE mix.

| Specification | ψ_PRE | W1 | Level, ψ_POST at the PRE mix | W1 contains 0 | W1 excludes −ψ_PRE |
|---|---|---|---|---|---|
{t['d']}

Counted from the close, the level stays between +0.023 and +0.029 whichever price is used. That stability does not survive a
clock that starts at the open. In E4b, W1 is positive with an interval excluding zero: there ψ at the PRE mix rose.

The E1 intervals for ψ_POST(common), E_post, A_common, C1, C2, W2 and both midpoints are withdrawn (Addendum 8 note, item 4).

## Six large categories (descriptive)

ψ PRE → POST; change with interval. Eighteen comparisons, no correction.

| Category | Primary | E4a, without day 0 | B1, 24h after open |
|---|---|---|---|
{t['categories']}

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
  contract and {pct(occ['share_with_field'], 0)} of POST, and it looks like a scheduled end. Addendum 9 uses `expected_expiration_time` instead.

## Checks

- Every estimator with a stored result was first run on the stored data and returned it: largest difference {reproduced:.0e}. The
  maker margin matches on all {m0['n_maker'] + m0['n_taker']:,} trade sides.
- The faster code is tested against the code it replaces, layer by layer and price by price. The rebuilt day-0 prices equal the
  panel's for all {new['prices']['contracts']:,} contracts.
- Reproduce: `python tools/fetch_market_timing.py`, then `python tools/run_second_pass.py`.

## Appendix

Event-study coefficients, by month from adoption:

| k | Stored | Repaired |
|---|---|---|
{t['event_k']}

δ̄ by lookback day:

| Day | δ̄_fee, stored | δ̄_fee, repaired | δ̄_pub, stored | δ̄_pub, repaired |
|---|---|---|---|---|
{t['horizon']}

Fee ribbon, maker margin by assumed maker rate:

| Rate | Stored | Repaired |
|---|---|---|
{t['ribbon']}
"""
