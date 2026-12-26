# Analysis Plan

**Committed:** 2026-07-16 (UTC). **Status:** primary document. §1–§6 unchanged since commitment; see §7 Addendum 1 (2026-07-28) for the construction re-pins forced by R1's reproduction, Addendum 2 (2026-07-28) for the fee schedule sourced from primary artifacts, Addendum 3 (2026-07-28) for the fee question's move to a series-level difference-in-differences, and Addendum 4 (2026-07-28) for the decision to collect the full R2 window and δ_pub's stated controlled sub-window — all made before any R2 estimate existed.

This document expands `Claude.md` (v1.1) §2/§4/§5 into exact equations, thresholds, and inequalities, committed once, before any R2 estimate is computed — per the spec's own requirement ("Commit `docs/analysis_plan.md` ... BEFORE computing any R2 estimate") and this repo's honesty framing: historical data means this is **specification commitment**, not outcome-blind pre-registration. R3 (§4 below) is the only genuinely prospective arm. Any later change is appended as a dated addendum (§7), never a silent rewrite of §1–§6 — the same append-only discipline the sibling lab's `docs/pre_analysis_plan.md` follows.

No R2 data has been analyzed as of this commitment — Phase 2 (fetch) is in progress and Phase 3 (R1 construction) has not run.

---

## 1. R1 — reproduction (2021 → 2025-04-30)

**Sequential gate**, before any estimate comparison: reconcile construction counts against BDW's pinned integers — 12,403 events / 46,282 Yes contracts / 156,986 Yes prices [Yes-only basis], 106,209+106,209 tail counts [doubled Yes+No basis]. Divergence on overlapping deterministic data is a coverage/filter question, not a sampling question — BDW's own standard errors are **not** the tolerance for this gate. Count deltas are reported first; estimate deltas (ψ, α, maker/taker split, etc.) are compared only after coverage is accounted for.

**Verdict vocabulary**, fixed here, applied per quantity:

- **confirmed** — counts reconcile within a documented coverage gap, AND sign + significance pattern reproduce.
- **partially confirmed** — pattern reproduces, magnitudes are materially different (quantified, attributed to coverage where possible).
- **diverged** — sign or significance pattern breaks on reconciled data.

## 2. R2 — extension (2025-05-01 → 2026-06-30)

### 2.1 Primary estimand

One pooled, category-interacted Mincer–Zarnowitz regression on Yes prices (cents), event-clustered standard errors, wild cluster bootstrap for any cell with fewer than 50 event clusters:

```
(Y − P) = α_c + ψ_c·P + Σ_b [ α_{b,c}·D_b + δ_{b,c}·(D_b·P) ] + ε
```

- `c` — category (interactions, not fixed effects, since ψ is a slope).
- `b ∈ {fee, publication}` — boundary dummies: `fee` = 1 on/after 2025-05-01, `publication` = 1 on/after 2025-09-08.
- The two primary test statistics are the **composition-weighted averages** `δ̄_fee` and `δ̄_pub`, weighted by the **frozen calendar-2024 category mix** (`data/frozen_2024_mix.json`, produced once during Phase 3's R1 construction from 2021–2025-04-30 data — an R1-window artifact, never recomputed from R2 data; Phase 7 refuses to run without it). Sports carries zero weight in this headline aggregate by construction (it did not exist in 2024) and is reported as its own stratum alongside it.

### 2.2 Verdict definitions (bind to formal tests, not per-window comparison)

Let `ψ̄_R1` be R1's reproduced full-sample ψ (§1) and its confidence interval. Verdicts are computed from a **cluster-robust test on the interaction coefficient `δ̄`** in the pooled regression above — never by comparing significance stars across separately-estimated per-window regressions (the informal trap BDW's own "diminishing bias" language falls into, and the trap this repo's methodological review flagged explicitly):

| Verdict | Condition |
|---|---|
| **persisted** | fail to reject `δ̄ = 0` AND reject `δ̄ = −ψ̄_R1` (full disappearance ruled out) |
| **attenuated** | reject `δ̄ = 0`, with `−ψ̄_R1 < δ̄ < 0` |
| **vanished** | fail to reject `δ̄ = −ψ̄_R1` AND reject `δ̄ = 0` |
| **reversed** | reject `δ̄ = 0`, with `ψ̄_R1 + δ̄` significantly `< 0` |
| **indeterminate** | none of the above cleanly hold — reported as such, never forced into the nearest label |

Applied separately to `δ̄_fee` and `δ̄_pub`.

### 2.3 Composition decomposition (mandatory companion to the headline)

```
Δψ_agg = Σ_c w̄_c · Δψ_c        (within)
       + Σ_c Δw_c · ψ̄_c        (between)
```

weights `w_c` from the frozen 2024 mix (§2.1). Any narrative sentence about "the bias" changing refers to the **within** component only; the between component is reported alongside, never folded into the headline claim.

### 2.4 Control venue (secular-trend check, not a difference-in-differences)

Polymarket's own monthly ψ path, same MZ spec, over **2025-05 → 2025-12 only** — computed from the SII-WANGZJ archive, which ends 2025-12-31. **Coverage gap, stated plainly:** R2's final ~6 months (2026-01 → 2026-06) have **no control venue**. Extending the archive is not merely unavailable — Polymarket's own 2026 fee reform begins January 2026 (crypto Jan, sports Feb, other categories Mar, per the sibling lab's sourced `data/fee_schedule.yaml`), so even a hypothetically longer archive would contaminate the control with Polymarket's own treatment inside this window. The Kalshi-vs-Polymarket differential is reported only over the covered sub-window; the later period is described as uncontrolled, not silently extrapolated.

Three caveats carried verbatim into any write-up:

1. Polymarket's tail bias is *reversed* relative to Kalshi's (Qin & Yang 2026) — this control informs market-wide secular efficiency drift, not level or sign; "parallel trends" language is not used.
2. Archive provenance: a different repository, a different use (the market's own calibration path, not a model-skill claim) — the sibling lab's own archive-usage guardrail does not apply here, and this line states why rather than leaving it to be inferred.
3. Spillover: BDW's publication could in principle move Polymarket too via cross-venue arbitrageurs. If the control shows a comparable δ at the same dates, that is reported as strengthening the secular-trend explanation, not as a defect in the design.

### 2.5 Secondary / descriptive (no verdict vocabulary, no escalation power on their own)

- Maker/taker return gap and the maker ≥50c margin over time, in the three fee layers (§3.2).
- Tail-bin (≤10c) post-fee loss rate path.
- Monthly ψ paths per category (illustration/descriptive; the composition-weighted `δ̄` tests in §2.2 are the inferential object, not a scan over these monthly points).

### 2.6 Horizon robustness (labeled, not a headline estimand)

The 10-daily-lookback panel pools observations across up to 11 horizons-to-close per contract. Re-estimate:

1. horizon-stratified ψ (ψ per lookback-day bucket), and
2. a one-observation-per-contract closing-price-only spec.

A `δ̄` that survives both is treated as evidence against pure horizon-composition drift; one that doesn't is reported as such, not discarded.

## 3. Fee handling

### 3.1 Return convention (pinned once)

For a buyer of side *s* at price *P* with per-contract fee *f*:

```
r = (payout − P − f) / P
```

Never subtract a per-notional fee from a per-capital return — the resulting 1/P bias is ≈20× at 5c and ≈2× at 50c, concentrated exactly on the tail bins and the ≥50c threshold the R2 headline depends on.

### 3.2 Three fee layers, every maker/taker quantity

| Layer | Definition |
|---|---|
| (a) gross / zero-fee | no fee subtracted |
| (b) net of own-era fees | the fee schedule in force on the trade's own fill date (`data/fees.yaml`) |
| (c) fee-held-constant counterfactual | the pre-2025-05 (taker-only) schedule applied to post-2025 trades |

The persistence narrative reads off layers **(a) and (c)**; layer (b) alone conflates fee incidence with behavioral change and is reported alongside, not as the headline.

### 3.3 Fee-sensitivity ribbon (pre-registered detectability rule)

For every fee-conditional R2 headline (tail-bin post-fee loss, maker/taker gap, maker ≥50c margin): recompute across a fee grid {zero-fee; BDW's pre-2025 taker formula `0.07·P·(1−P)`; the sourced post-2025 maker/taker rates ± a plausible band}, and report the **break-even fee rate** that drives each margin to zero.

**Pre-registered rule:** if a margin's sign flips anywhere inside the plausible fee band, that result is labeled **fragile** in the write-up, and — per §5 below — cannot trigger escalation on its own.

## 4. R3 — prospective arm (firewalled)

From 2026-07-04, the lab's live Kalshi collection adds order-book depth/spread covariates BDW's own tape lacks. Small *n*; labeled supplement only, never pooled with R1/R2's own estimates.

**Firewall rule:** R2's verdict (§2.2) is computed and locked to its own output artifact **before** any R3 number is examined. R2's narrative is not revised in light of R3, even if R3 is suggestive. This rule exists specifically because R3's window (from 2026-07-04) mechanically overlaps R2's tail (through 2026-06-30) — without a firewall, an analyst could let R3's early signal color how an ambiguous R2 verdict gets written up.

## 5. Escalation rule (bound to §2.2's tests, no informal language)

Escalate from a replication note to a standalone short paper **iff**:

```
( δ̄_fee  rejects zero at 5%, under the primary composition-weighted test )
                              OR
( δ̄_pub  rejects zero at 5%, under the primary composition-weighted test )
                              OR
( the maker ≥50c margin changes sign between layers (a) and (c)
  AND survives the entire fee-sensitivity ribbon — i.e. is NOT labeled "fragile" per §3.3 )
```

No other trigger. "Materially regime-shifted" is not used as a standalone justification anywhere in this repo's write-up — every escalation claim traces to one of the three conditions above.

## 6. Honesty framing (stated once, applies throughout)

This is **specification commitment**, not outcome-blind pre-registration: the data (2025-05 → 2026-06-30) already exists on Kalshi's servers as of this document's commitment date, even though this repo has not yet fetched or examined it (Phase 2 fetch is in progress; Phase 3 R1 construction, which the R2 pipeline in §2 depends on for the frozen 2024 mix, has not run). R3 (§4) is the only genuinely prospective arm — its data literally does not exist yet for markets closing after this document's commitment date. The verdict thresholds in §2.2, the fee layers in §3, and the escalation rule in §5 are fixed now, before any R2 estimate exists, specifically to remove analyst discretion at write-up time.

## 7. Addenda

### Addendum 1 — construction re-pins from R1's reproduction (committed 2026-07-28, UTC)

**Still before any R2 estimate.** `reports/r2/` does not exist and neither `kmt r2` nor any δ estimate has been computed as of this addendum. Everything below was decided from R1's reproduction against BDW's *published* integers, never from R2 data. §1–§6 above are unchanged, per this document's own append-only rule.

Why an addendum rather than an edit: R1's reproduction showed BDW's prose underdetermines their construction in three places, and each was resolved by measurement. The plan committed on 2026-07-16 described constructions we no longer use, so leaving it unamended while running R2 would have meant claiming commitment to a specification the code does not implement. Full evidence in `docs/r1_reproduction_findings.md`; the deciding numbers are restated here because they are what the commitment now rests on.

**Legitimacy of calibrating against their integers.** §1's sequential gate is what makes this sound rather than circular: counts define the *sample*, ψ is the *result*. Tuning the sample definition to reproduce their sample is calibration; tuning ψ to reproduce their ψ would be circular and is not done anywhere. Where a quantity under test *is* itself the target — the maker/taker figures — the construction was instead read off the source paper directly (item 4), precisely because inferring it from those integers would have been circular.

**1. Volume filter — CONTRACTS, not dollar notional (primary).** BDW write "volume ≥ \$1,000"; Kalshi's `volume` field is denominated in contracts and the API exposes no notional field. At the volume-filter stage our independently collected universe gives 44,946 contracts against their 46,282 (−2.9%) and 12,416 events against their 12,403 (**+0.1%**). The dollar-notional reading is retained as a **reported sensitivity branch** (it roughly halves the sample), logged under its own `universe_log` label so it cannot narrow the primary universe.

**2. No-trade lookback days — BACKFILL, not skip (primary).** Their own n decides it: 156,986 / 46,282 = **3.39** prices per contract, unreachable under skip (we measure 2.50; backfill gives 3.72, so the two rules bracket their value). Skip additionally dropped whole contracts, not just rows — 21.2% of in-scope contracts had no trade inside their closing ET day and contributed nothing at all. Skip is retained as a reported sensitivity branch. This amends the construction pin in `Claude.md` §3, which was itself amended on 2026-07-26 with the same evidence.

**3. Return-by-band entry price — every panel observation, not the closing day alone.** Their stated ≈ −20% average pre-fee return decides it: all observations give −0.250, closing-day-only gives −0.701. This also makes the Fig 5 figure and the MZ regression describe the same sample.

**4. Maker/taker basis — the doubled PANEL, not the fill tape.** Read directly off the primary PDF rather than inferred: Table 10 totals 313,972 observations with Makers exactly 156,986 (the doubled panel, one role per side), and the text states "because we include the same contract at different points during its lifetime … up to 11 times", which only parses on a panel basis. Roles follow the taker side of the trade that set each observation's price. Fees are asymmetric by construction — Figure 6 reports *post-fee* returns and makers were fee-exempt in their window.

**5. Binding consequence for R2 — one construction on both sides of every boundary.** δ measures the *change* in ψ at the fee and publication boundaries within our own data, and §2.2's verdicts reference our own `ψ̄_R1`. A panel or filter rule that differed across a boundary is the one thing that would actually break identification, so the primary construction (items 1, 2, 4) is applied uniformly to the R1 panel, the R2 panel and the pooled cross-boundary fit. Level fidelity to BDW is an R1 goal; internal consistency is R2's. This tightens §2.1 without altering its equation or thresholds.

**6. Fee-boundary precision — a disclosed limitation, not a change.** The source paper says only that "Kalshi began to charge fees on Makers after April 2025", with no date and no rate. `data/fees.yaml`'s 2025-05-01 therefore stands as an operationalization of that sentence, and the 0.0175 maker rate does **not** come from the paper and remains unconfirmed against a primary artifact. §3's three fee layers and §3.3's break-even ribbon are unchanged; the ribbon is what carries this uncertainty, and the "fragile" rule in §3.3 continues to withhold escalation where a margin's sign flips inside the plausible band. The paper *does* confirm the taker formula verbatim — `$0.07·P(1−P)`, order total rounded up to the nearest cent — which is what §3.1 and the implementation use.

**Unresolved dependencies as of Addendum 1, recorded so their absence is not discovered at write-up:**

- **Polymarket control venue (§2.4).** ~~The SII-WANGZJ archive carries no category column, so the Polymarket→Kalshi strata mapping §2.4 calls for cannot be built from it as it stands.~~ **RESOLVED 2026-07-28.** The archive still has no category column, but it does carry `event_slug`, `slug`, `event_title` and `question`, and the strata are now recovered from that text by ordered regex rules in `data/category_map_polymarket_kalshi.yaml` v2. Coverage on the control window: **94.7% of markets, 84.8% of volume** (`tools/measure_polymarket_categories.py`, 210,366 markets). An unrecognised market keeps `category = None` and still contributes to the market-wide ψ path, which is §2.4's headline and never depended on the strata; coverage is reported alongside any stratified figure rather than treated as a target to maximise. Two corrections came with it: the file's Kalshi-side vocabulary had been guessed from site navigation and was wrong in both directions (it contained "Culture", which does not exist in Kalshi's data, and omitted Exotics, Financials, Mentions, Commodities, Transportation, Companies, Social and Education), and the rule vocabulary is now built from measured token frequencies over the control window rather than from intuition.
- **R2 quote coverage.** As of this addendum, quotes exist for only 2 of R2's 14 months (2026-05, 2026-06); the months bracketing the publication boundary are not yet fetched. No δ can be computed until they are. This is a collection gap, not a specification change, and it is being closed before §2.1 is run.

### Addendum 2 — the fee schedule, sourced from primary artifacts (committed 2026-07-28, UTC)

**Still before any R2 estimate.** `reports/r2/` does not exist and no δ has been computed. Nothing below was learned from outcome data: every fact comes from documents Kalshi published, and the design consequence follows from what those documents *say the treatment was*, not from how any estimate came out. §1–§6 remain unchanged.

**This supersedes Addendum 1 item 6**, which recorded the maker fee's date and rate as unconfirmed and carried the uncertainty in §3.3's ribbon. They are now sourced, and the sourcing changed more than the two numbers.

**Evidence.** 16 dated captures of `kalshi.com/docs/kalshi-fee-schedule.pdf` spanning 2021-07 → 2026-02, archived in `docs/sources/fees/` with the parse in `version_history.json` (`tools/fetch_fee_schedule_history.py`); plus per-series `fee_type`/`fee_multiplier` for all 12,231 series from Kalshi's API, frozen in `data/series_fee_catalog.json` (`tools/fetch_series_fee_catalog.py`). `data/fees.yaml` is now generated from those two inputs by `tools/build_fees_yaml.py` and is no longer hand-written.

**What the artifacts say, against what the plan assumed:**

| | Assumed | Sourced |
|---|---|---|
| Maker fee, effective | 2025-05-01, read off BDW's "after April 2025" | **2025-05-13**, the document's own "Last Updated" stamp |
| Maker fee, form | `0.0175·C·P·(1−P)` | first **`round up(0.0025 · C)`** — flat per contract, no price dependence — becoming the quadratic 0.0175 form on **2025-07-08** |
| Maker fee, scope | exchange-wide | **an enumerated list of series**: 29 at introduction, 39 from 2025-06-05, 48 from 2025-07-08, 101 from 2025-09-02, 111 from 2025-09-17 |
| Taker fee | 0.07 throughout | 0.07 from 2021-08-01, but **0.14** in the 2021-07-20 capture, and **0.035** for S&P500 (`INX*`) and Nasdaq-100 (`NASDAQ100*`) markets in every capture from 2022-09 on |

BDW's own sentence is confirmed in direction and sharpened: makers were free everywhere until 2025-05-13, which is after their 2025-04-30 cutoff. Their uniform `0.07·P(1−P)` is confirmed verbatim as the *general* rate.

**Consequence for R1 (implemented).** R1's primary net-return figures are now priced with BDW's stated model explicitly (`fees/schedule.py:bdw_fee_model`), not with the sourced schedule, so that any gap against their Fig 5 is theirs to explain rather than an artifact of our fee model. The sourced schedule runs alongside as a reported sensitivity. The difference is itself a finding: the half-rate carve-out covers **18.3%** of R1's in-scope universe (7,266 markets) and 45 in-scope markets closed while the rate was 0.14. Neither appears in BDW's single-formula treatment. Gross returns and every ψ are untouched — fees enter only the net-return figures.

**Consequence for R2 (design question, deliberately NOT resolved here).** §2.1's `δ_fee` is specified as a break at a single exchange-wide date. The artifacts say there was no exchange-wide fee change: the fee reached an enumerated minority of series, and the size of that minority moved every time the list was revised. Measured on our own in-scope universe (`tools/measure_maker_fee_treatment.py`), with treatment read from `fees.yaml`'s dated lists:

| Window | Treated markets | Treated volume |
|---|---|---|
| First list era, 2025-05-13 → 2025-07-07 | 8.0% | 61.0% |
| All pre-October lists, 2025-05-13 → 2025-09-17 | 14.4% | 66.2% |
| Whole R2 window | 4.5% | 41.6% |

Monthly, the treated share of markets runs 5.5% (2025-05) → 9.4% → 17.6% → 14.5% → 32.0% → 33.5% (2025-10) → 22.9% → 16.7%, then decays through 2026 as the market count explodes.

*(Correction, same day: an earlier draft of this addendum reported 5.3% / 25.9%. That was computed from the 29-series introductory list alone over a window that did not match the fee's effective date, and it understates the treatment on both margins. The figures above use the full dated schedule.)*

So the treated set is a **minority of markets but a majority of volume** — and the MZ regression weights observations, not dollars, so what `δ_fee` actually sees is the market-count share: a step dummy applied to a sample most of whose observations were never treated, with treatment intensity that quadruples and then halves inside the window. A single break date is a poor description of that regardless of how the estimate comes out.

The same fact supplies the remedy: treated and untreated series coexist in the same months, giving a within-venue control group and a genuine difference-in-differences for the fee question — stronger identification than the pre/post break the plan committed to, and partly immune to the composition problem of §2.3 because sports grows in both arms. Recording it here rather than adopting it silently: switching a primary estimand is a specification change, it is the author's call, and R2 cannot run until quote collection finishes anyway. Whichever is chosen, `δ_pub` is unaffected — publication *was* an exchange-wide event.

**Remaining gap, carried explicitly.** From the 2025-10-01 version Kalshi removed the series list from the PDF and deferred to `kalshi.com/fee-schedule`, which is client-rendered and whose Wayback captures are empty shells. Per-series scope for 2025-10-01 → 2026-06-30 is therefore not directly observable. The two dated endpoints are **not nested** — 6 series left the list on 2025-09-17 and 8 more are absent from today's catalog, while 27 joined — so `fees.yaml` records evidence bounds, not logical ones: 103 series in both (primary), 138 in either. §3.3's ribbon is what carries the span, and §3.3's "fragile" rule continues to withhold escalation where a margin's sign flips inside it.

### Addendum 3 — the fee question moves to a series-level DiD (committed 2026-07-28, UTC)

**Still before any R2 estimate.** `reports/r2/` does not exist; `kmt r2` has not been run and no δ of any kind has been computed. This addendum resolves the design question Addendum 2 recorded and left open. It is a **specification change made from an institutional fact, not from data**: Kalshi's own published schedules say who was charged and when, and nothing here depends on how any estimate comes out. §1–§6 remain unchanged.

**What changes.** For the FEE question only, the primary estimand becomes the difference-in-differences coefficient `δ_did`, from

`(Y−P) = α + ψ·P + α_E·Ever + δ_E·(Ever·P) + Σ_m [α_m·D_m + δ_m·(D_m·P)] + α_D·Now + δ_D·(Now·P) + ε`

where `Now = 1` if the market's series carried a maker fee on the day it closed, `Ever = 1` for every row of a series treated at some point inside the panel, and `D_m` are calendar-month dummies. Month terms enter in the **slope** as well as the level, because the estimand is a slope. `δ_D ≡ δ_did` is identified from variation *within a month, between* series that had the fee that month and series that did not.

`Now` is read from `data/fees.yaml` through the same `entry_for` lookup the net-return layers use, so the DiD and the fee layers cannot disagree about who was treated. Treatment is time-varying and staggered by construction, matching the five dated list revisions.

**Why this rather than §2.1's `δ_fee`.** §2.1 tests a break at one exchange-wide date, and there was no exchange-wide fee change. Two things follow from the treatment measurements in Addendum 2. First, the regression weights observations rather than dollars, so `δ_fee`'s post-dummy is applied to a sample in which only 8–14% of observations were ever treated in the relevant months. Second, and worse for a step dummy, treatment intensity is not a step: the treated share of markets runs 5.5% → 9.4% → 17.6% → 14.5% → 32.0% → 33.5% and back down, as Kalshi revised the list five times. The DiD instead compares treated and untreated series observed in the same months, which uses the variation the revisions actually created — and it additionally absorbs the sports-composition shift §2.3 exists to handle, since sports grows in both arms.

Note what this argument does **not** claim: the fee was not economically marginal. By volume the treated series were 61% of the first-list era and 66% through 2025-09-17. The case against `δ_fee` is about what the estimator sees and how the treatment is shaped, not about the fee being small.

**`δ_fee` is retained, computed, and written to the locked artifact unchanged.** Reporting only the new estimand would hide a specification change instead of recording one. Both appear in `reports/r2/verdict_lock.json`; the paper reports both and says which is primary and why.

**Verdict vocabulary for `δ_did`**, fixed here before any estimate, mirroring §2.2's structure with `ψ̄_R1` as the reference bias:

- **persisted:** fail to reject `δ_did = 0` AND reject `δ_did = −ψ̄_R1`;
- **attenuated:** reject `δ_did = 0` with `−ψ̄_R1 < δ_did < 0`;
- **eliminated:** fail to reject `δ_did = −ψ̄_R1` AND reject `δ_did = 0`;
- **reversed:** reject `δ_did = 0` with `ψ̄_R1 + δ_did` significantly < 0;
- **not identified:** the design has no treated rows, no controls, or a single month. Reported as such, **never as a null** — `fit_did` returns `None` here rather than a zero.
- indeterminate combinations reported as such, no forcing.

**Staggered adoption, disclosed not discovered.** Two-way fixed effects with staggered treatment is the Goodman-Bacon / Callaway–Sant'Anna problem: already-treated units act as controls for later-treated ones, and heterogeneous dynamic effects can give some comparisons negative weight. Every run therefore reports **two** fits — the TWFE one above and a **clean-controls** variant in which treated observations are compared only against never-treated series. Agreement is the evidence that weighting is not driving the result; on disagreement, the clean-controls estimate is the one reported.

**Escalation (§5), tightened not loosened.** The fee arm's trigger now reads off `δ_did`, and requires rejection at 5% in **both** fits. That is a stricter bar than §5's original single test on `δ̄_fee`, so this cannot manufacture an escalation that the committed rule would have withheld. `δ̄_pub` and the maker-margin trigger are untouched.

**`δ_pub` is unaffected.** Publication was an exchange-wide event; §2.1's specification for it stands exactly as committed.

### Addendum 4 — the R2 window is collected in full, and δ_pub gets a stated controlled sub-window (committed 2026-07-28, UTC)

**Still before any R2 estimate.** No δ of any kind has been computed; as of this addendum **no month before 2026-05 is analysable at all** (see the readiness table below), so there is nothing to have looked at.

**The decision: collect §2's window in full, 2025-05-01 → 2026-06-30.** It was measured against a cheaper alternative and the alternative was declined.

Measured readiness on 2026-07-28, where "analysable" means quoted, spread-passing, and with Pass 2's tape present:

| Months | Eligible | Quoted | In scope | Analysable |
|---|---|---|---|---|
| 2025-05 … 2025-12 | 103,841 | 29,798 | 26,751 | **0** |
| 2026-01 … 2026-04 | 219,222 | **0** | 0 | **0** |
| 2026-05, 2026-06 | 530,823 | 102,758 | 58,750 | 58,750 |

Everything analysable today sits *after* both boundaries, which is why neither δ exists yet. Collection is three serial steps, not one: boundary-month quotes (≈48h at the measured 1,548 markets/hour), Pass 2 for the ~93,000 markets that will pass the spread filter with no tape at all, then the same two steps for 2026-01 … 2026-04.

**Why the full window rather than truncating at 2025-12-31.** Truncation was the cheap option and had a real argument behind it: the Polymarket control archive ends 2025-12-31, so the analysis window and the control window would coincide. It was declined because the control was never doing identification work — §2.4 says so in terms, and Polymarket's reversed tail bias puts parallel-trends language off the table. What truncation would actually cost is the thing the paper is about: BDW's §6 question is whether the biases persist *now that they have been documented*, and a 2025-12-31 cutoff measures **3.7 months** after the 2025-09-08 publication. The full window measures **~10 months**. Post-publication decay is a multi-year literature; three months is not a persistence test.

**What the control's absence in 2026 does and does not cost, stated so it is not discovered later.** It is asymmetric:

- **`δ_fee` is unaffected across the whole window.** Its identification is now within-Kalshi (Addendum 3): treated and untreated series in the same months, which needs no second venue.
- **`δ_pub` has no within-Kalshi control** — publication hit every series — so the secular-trend check is the only external check it had. Therefore: **δ_pub's controlled sub-window is 2025-05-01 → 2025-12-31, and everything after it is an uncontrolled extension of the horizon.** The two are reported as separate rows, never averaged into one figure.
- This is structural, not a collection gap. Polymarket's own staggered 2026 fee reform (crypto January, sports February, the rest March) means even a longer archive would carry Polymarket's own treatment inside our window. No archive fixes it; only a different control venue would, and none is in scope.
- A weak but genuine internal substitute is available and will be reported alongside: a **placebo on the categories BDW found no bias in** (politics, entertainment — their Table 8). If publication drove a change, it should appear where the bias was and not where it was not.

**Timeline consequence, recorded rather than left implicit.** §6's mid-August draft date does not survive this decision, and the operator accepted that explicitly ("время терпит"). The draft moves with collection; nothing in §2's specification, thresholds or verdict vocabulary changes.

### Addendum 5 — the venue in §5 no longer exists, and the output splits in two (2026-08-27, UTC)

**After the verdict, and it changes no estimand.** This addendum records a
publishing fact and its consequence for how the results are written up. Nothing
in §1–§6, no threshold and no verdict is touched; the escalation determination
(`reports/r2/escalation.json`, no triggers) stands as computed.

**What was checked.** §5 names two default venues for the non-escalated path:
"IJF replication section or IREE". Both were verified before drafting:

- **IREE no longer exists.** It has been replaced by the *Journal of Comments
  and Replications in Economics* (JCRE), which **requires the replicated study
  to have been published**. Bürgi, Deng & Whelan remains a working paper (the
  January 2026 version; CEPR DP 20631, CESifo WP 12122, UCD WP2025_19, GWU
  2026-001, MPRA 126350), so this route is closed until they appear in a
  journal.
- **No dedicated replication section could be confirmed at the IJF.** Its author
  guidelines set out data and code policy for regular submissions; a replication
  article type was not found. §5's assumption that one exists is unverified and
  is not relied on.

So §5's default — "a replication note" — is not an executable instruction as
written. Not because the result is weak, but because the genre was assumed to
be available and is not.

**Consequence, decided by the operator on 2026-08-27.** The work is written as
two papers plus an immediate preprint:

- **Paper A** (`reports/final/paper_a_composition.md`), submitted now: the
  composition confound as the headline contribution, the primary-sourced fee
  schedule, and the persistence estimate. The replication appears only as a
  short validation section pointing at Paper B.
- **Paper B** (`reports/final/paper_b_replication.md`), held: the full
  replication of BDW's own window, with the count reconciliation, the two
  construction re-pins, the maker-return divergence and the 63-contract filter
  that does not reproduce. Submitted to a replication outlet once the original
  is published.
- **A preprint now**, because the priority risk is real and dated: BDW invited
  this question in print and run their own pipeline, and Becker (2026) — Kalshi,
  72.1M trades to November 2025 — appeared on SSRN on 2026-08-01, three weeks
  before this draft.

**The split is designed so neither paper carries the other's substance.** Paper
A owns the post-boundary window, the fee reconstruction and the DiD; Paper B
owns the original's window and its divergences, and cites Paper A for the fee
schedule it uses as a robustness input. Self-overlap is the one real hazard of
publishing twice from one body of work, and this is the line drawn to avoid it.

**What did not change.** Escalation was determined under §5 as amended by
Addendum 3 and did not fire. Paper A is not the "standalone short paper" §5
contemplates: that paper would have been a persistence claim strong enough to
stand alone, and this one is not, precisely because the identified estimate is
null. Paper A's claim is methodological — that aggregate before/after
comparisons on this venue are contaminated, by a measured 41% — which §5's
escalation rule never governed and does not license.

### Addendum 6 — the event study is post-hoc, and its two halves differ in status (2026-08-27, UTC)

**Recorded after the fact, which is the whole point of recording it.** The
event study in `reports/r2/event_study.json` and §6.3 of Paper A was NOT
pre-specified. It was written on 2026-08-27, after `delta_did` had returned its
tight null, in response to a critique that the parallel-trends assumption was
nowhere stated or tested. §1–§6 and every threshold are untouched; the locked
verdict is untouched.

**Why the two halves are not the same kind of object.**

The **pre-period test** is a validity check on an identifying assumption. It
could only ever undermine the design, never manufacture a result, so running it
late costs nothing but a date — and a failure would have been reported as
readily as the pass that occurred (chi2(5) = 3.24, p = 0.66). Validity checks
added post-hoc are unconditionally admissible in a way hypothesis tests are not.

The **post-period joint test** is a hypothesis test conducted after a
pre-specified test returned zero, and it returned p = 0.021. That is exactly the
shape an innocent specification search produces, and the estimate it supports —
a transitory reduction in the bias at three to four months — is interesting
enough to be tempting. It is therefore **labelled exploratory** in the abstract,
the introduction, §6.3, §6.4 and the conclusion, and the pre-specified null
remains the headline answer to the fee question.

**Why this is stated rather than quietly absorbed.** The paper's own argument is
that aggregates hide structure and that the order of operations matters. A paper
making that argument has no standing to be casual about the order in which its
own analyses were run. The correct disposition of an exploratory finding is a
pre-specified test on data not yet used, and that is what the conclusion asks
for rather than claiming the effect is established.

**Precedent this sets for the repo.** Any analysis added after an estimate is
known carries its date and its status in the paper that reports it. A validity
check says so and needs no further defence; a hypothesis test says so and is
labelled exploratory unless it was committed in advance.

### Addendum 7 — the composition result is wrong as published, and is recomputed under a specification fixed here (2026-12-26, UTC)

**Status: post hoc, and written knowing the published result is wrong.** This is
not a pre-registration. §2.3's formula, its output in
`reports/r2/verdict_lock.json`, and the "41% is composition" claim built on it
were all known, and known to be defective, before this was written. What is
fixed in advance is the replacement: the specification and the reporting rule
below are committed before any number they define has been computed.

**The defect.** `r2/decomposition.py` computes `within = Σ w0·Δψ` and
`between = Σ Δw·ψ0`, and defines the aggregate as their sum. Both terms use
base-period values, so the interaction `Σ Δw·Δψ` is dropped, and the change the
two terms are said to decompose was never measured. Re-derived from the locked
artifact alone, fee boundary:

| Quantity | Value |
|---|---|
| within, as published | +0.0399 |
| between, as published | +0.0278 |
| "aggregate", as published | +0.0677 |
| omitted interaction | −0.0842 |
| change in the weighted slope, computed as after minus before | −0.0165 |

The published total has the wrong sign, and "41%" is not a share of any measured
change. The within term is not robust to the choice of weights either: with
weights renormalised it is +0.040 on 2024 weights and −0.052 on post-window
weights. (At the publication boundary the omitted interaction is +0.0322, and
the published −0.0033 becomes +0.0289.)

Four further problems in the same calculation:

1. 15.2% of post-window contract weight has no category fit: `fit_all_categories`
   skips a null category, while `category_weights_from_panel` files it under
   "unknown". The post-window weights therefore sum to 0.848.
2. The post-window weights cover 14 months; the fee term covers only the step
   from 2025-05-01 to 2025-09-08.
3. The weights count contracts; the regressions weight rows.
4. Commodities enters with Δψ = −0.92. Thin categories had no rule.

`test_decompose_aggregate_is_always_within_plus_between` passes by construction
and could not have caught any of this.

**What is superseded, and what is not.** The decomposition in §2.3 is superseded
for reporting. `verdict_lock.json` and `r2/decomposition.py` are left as they
are: they are the record of what was run. δ̄_fee and δ̄_pub (§2.1) and the verdicts
bound to them never used the between term or the aggregate, so this defect does
not reach them; the weight-sensitivity of the within term does bear on how δ̄_fee
may be described, and is recorded here for that reason.

#### Specification

**Samples.** PRE: in-scope Yes rows with market close in 2021-01-01 → 2025-04-30.
POST: 2025-05-01 → 2026-06-30. UTC, the same windows the R1/R2 scopes already
use. One construction on both sides: volume in contracts, prices carried
forward. Source: `data/pooled_panel.parquet`, the panel `kmt r2` was fitted on
(n must equal the locked 124,732 + 1,205,713).

**A — measure the total.** Pooled Mincer–Zarnowitz slope, `(Y−P) = α + ψP + ε` in
cents, fitted separately on all PRE rows and all POST rows. `A = ψ_post − ψ_pre`.

**B — hold the mix fixed, both ways.** Rows are reweighted so that a sample's
category shares equal the other period's. Shares are **row** shares, over the
categories present in both periods; every row of category c gets weight
`share_other(c) / share_own(c)`; the slope is the weighted least squares slope.

- `C1 = ψ_post − ψ_post(PRE mix)`, `W1 = ψ_post(PRE mix) − ψ_pre`
- `C2 = ψ_pre(POST mix) − ψ_pre`, `W2 = ψ_post − ψ_pre(POST mix)`
- midpoints: `C = (C1+C2)/2`, `W = (W1+W2)/2`

All slopes in B are on common categories, so each pair sums exactly to
`A_common = ψ_post(common) − ψ_pre(common)`. Categories that exist in only one
period get their own lines: `E_post = ψ_post(all) − ψ_post(common)` and
`E_pre = ψ_pre(all) − ψ_pre(common)`, with `A = A_common + E_post − E_pre`.

Rows with no category are one category, "(unmapped)", in both periods. If it is
present in only one period it falls into that period's own line like any other.

**C — uncertainty.** Event-cluster bootstrap, 999 draws, seed 20261226. The unit
is the event (`event_ticker`, falling back to the ticker), drawn with replacement
from the pooled list of PRE and POST events, so an event with markets on both
sides of the boundary is drawn whole. Category shares and the set of common
categories are recomputed in every draw. Intervals are 2.5–97.5 percentiles. The
analytic event-clustered interval for A is reported beside it as a check.

**D — reporting rule.** A percentage share is quoted **only if** the 95% bootstrap
interval for A excludes zero **and** C1 and C2 have the same sign. If allowed, the
share is midpoint C over A_common, with E_post reported as a share of A
separately. Otherwise the components are reported and the share is stated to be
not identified. The primary specification decides; no sensitivity can license a
percentage the primary refuses.

**E — sensitivities**, each with the same bootstrap:

1. Calendar 2024 as PRE.
2. Categories with fewer than 50 event clusters in either period dropped from
   both samples. A category absent from one period has zero clusters there, so
   this also drops the one-period categories.
3. The unmapped markets. First describe them. Then map them mechanically, in this
   order: Kalshi's own category for the series in
   `data/series_fee_catalog.json`; failing that, the category of other markets in
   the same series in `markets`; failing that, they stay "(unmapped)". No price,
   outcome or slope is consulted.
4. Stale closing prices. The brief for this addendum cites Shah (2026, SSRN
   7658058) for the last trade on a game market often being made after the winner
   is known; that reference was **not** located in a search on 2026-12-26 and must
   be checked before it is cited anywhere. The check does not depend on it:
   - (a) lookback day 0 removed from both samples;
   - (b) one price per contract: the last trade at or before `close_time − 24h`,
     taken from the tape. This is **not** lookback day 1, which is anchored on the
     time of the last trade rather than on the close. Contracts with no trade by
     that instant are absent.

**Sports, reported separately** under the full panel, without day 0, and at 24
hours before close: ψ in PRE, in 2025-05-01 → 2025-09-07 and from 2025-09-08 on
(the locked regression's own split). Because "May to September" can also be read
as calendar months, the split at 2025-10-01 is reported next to it.

**F — tests.** A synthetic two-category panel in which both weights and slopes
change, with the total computed independently of the components; the old formula
must fail it. Each pair's identity must hold to 1e-10.

**A limitation stated in advance.** W is not pure behaviour. Category shares are
the only thing held fixed, so W also absorbs changes inside a category: its price
distribution, its horizon mix, its series. And ψ here is a pooled slope without
category intercepts, so C includes differences in category price levels as well as
in category slopes.

**Outputs.** `reports/r2/decomposition_v2.json` and
`reports/r2/decomposition_v2.md`, from a new module. The paper, the README and the
SSRN text are not edited by this work.

#### Addendum 7, clarification (2026-12-26, UTC; before any estimate was computed)

E.3's mapping rule assumed the unmapped markets have a known series. They do not:
all 59,369 of them have a null `series_ticker` as well as a null `category`,
because Pass 1 never resolved their event metadata. The rule therefore needs one
step in front of it: the series is the prefix of `event_ticker` before the first
hyphen, and the category is then read from the catalog as already specified.

Checked on names alone. Among markets closing from 2025-12-01 on whose series is
known, the prefix equals the series for 284,566 of 284,868. (Over the whole panel
it is 344,239 of 365,277; the misses are pre-2025 markets listed under names that
predate Kalshi's `KX` prefix, and the unmapped markets all close in 2025-12 or
later.) Every unmapped prefix is in the catalog, and the catalog's category equals
the stored one for all 365,277 markets that have both. So nothing stays unmapped
under E.3.

The primary specification is unchanged: it keeps these rows as "(unmapped)".
There are none in PRE, so in the primary they are a POST-only category.

### Addendum 8 — second pass: the missing series, the price clock, and what may be said (2026-12-26, UTC)

**Status: post hoc.** Everything in `reports/r2/decomposition_v2.json` was known when
this was written, and so were the locked results it bears on. What is fixed here,
before any number in parts A to C exists, is the specification and the reading rules.
Results go to `reports/r2/second_pass.json` and `.md`. `verdict_lock.json`,
`escalation_run.json`, `event_study.json`, the paper, the README and the SSRN text are
not changed; new values are written beside the old ones.

**What is already known for part D, so that nobody reads it as a prediction.** The 95%
intervals for W1 in the six Addendum 7 specifications are in `decomposition_v2.json`:

| Specification | ψ_PRE | W1 |
|---|---|---|
| Primary | +0.0254 | +0.0000 [−0.0152, +0.0142] |
| E1 | +0.0386 | −0.0141 [−0.0320, +0.0038] |
| E2 | +0.0238 | +0.0016 [−0.0131, +0.0170] |
| E3 | +0.0254 | −0.0022 [−0.0189, +0.0121] |
| E4a | +0.0214 | +0.0026 [−0.0159, +0.0237] |
| E4b | +0.0108 | +0.0186 [+0.0038, +0.0322] |

The request for this pass took E3 as unknown. It is not: it passes the first reading rule
below. **Only B1 is unknown**, so B1 alone decides that rule.

#### A — repair the missing series

59,369 in-scope contracts have no `series_ticker` and no `category`. Both are recovered by
the rule already fixed in Addendum 7 (E.3 and its clarification): series = prefix of
`event_ticker` before the first hyphen, category = Kalshi's catalog entry for that series.
The result is called the **repaired panel**. Rerun on it, old and new side by side:

- both difference-in-differences fits; the event study with both joint tests;
- the three maker-margin layers and the ribbon (the ribbon reprices series-scoped rows, so
  it does read the series);
- δ̄_fee and δ̄_pub with their intervals and verdicts, and the horizon checks.

**Reproduce first.** Each estimator is first run on the unrepaired data and must return the
stored value. The maker margin is a per-fill Python loop that took about 1.6 hours per
pass and 19 for the ribbon; it is replaced by one SQL pass over the tape, which must
reproduce the three stored layers, the counts and all 11 ribbon points before its repaired
values are used.

#### B — is the price clock set by the outcome?

Lookback days count back from the last trade before `close_time`, and E4b counts back from
`close_time`. Kalshi may close a market early when `can_close_early` is true. If it closes
because the event has happened, "N days before close" is defined by a YES outcome: cheap
contracts then win too often in the days before close, which pushes the slope negative.
The negative slopes in E4a and E4b could be produced this way.

**B1, a clock fixed in advance.** One price per contract: the last trade at or before
`open_time + 24h`, for contracts with `open_time + 24h ≤ close_time`; and separately at
`open_time + 72h`, for contracts open that long. Contracts with no trade by then are absent.
Repaired panel, PRE and POST by close date as before, same bootstrap as Addendum 7 (999
event draws, seed 20261226). Reported: ψ_PRE, ψ_POST, A, C1, W1, C2, W2, midpoints, and the
Sports slopes. **"B1" in the reading rules means the 24-hour price**; the 72-hour price is
reported beside it, and a disagreement between them is stated.

The clock is fixed in advance but the sample is not entirely: contracts open less than 24
hours are outside the study's scope, and those closed before 72 hours leave the 72-hour
version, in both cases by actual close. How many contracts the 72-hour rule drops and their
YES rate are reported.

**B2, metadata.** `can_close_early`, `early_close_condition`, `expected_expiration_time`,
`latest_expiration_time`, `occurrence_datetime` for in-scope contracts, from public
endpoints at no more than 5 requests a second, in bulk where the endpoint allows. If full
coverage would take more than three hours: a random sample of 20,000 contracts per period,
allocated to categories in proportion, seed 20261226. By period, and for Sports:

- the share that can close early, and the share with
  `close_time < expected_expiration_time − 24h` ("closed early");
- the YES rate of the contracts that closed early against the rest;
- ψ with and without day 0 on (i) contracts that could not close early and (ii) those plus
  contracts that did not close early.

Set (ii) is not a clean sample: dropping contracts that closed early drops them partly
because of their outcome, so it can bias the slope the other way. Only (i) is free of that.
If the fields turn out to be overwritten after an early close, that is stated and B1 is
relied on.

**B3, day 0.** Among contracts with an `occurrence_datetime`, the share whose day-0 price
was traded after it. What the field records is checked first; if it is a scheduled start
rather than the moment the outcome was known, the share is described as that.

#### C — does the fee result depend on the clock?

The clean-controls fit on the repaired panel, without lookback day 0, and with the
24-hours-after-open price.

#### D — intervals for the fixed-mix result

W1 with its 95% event-bootstrap interval, and ψ_PRE on the same sample, for the primary
specification, E1, E2, E3, E4a, E4b and B1. The first six are quoted from
`decomposition_v2.json`.

#### Reading rules

1. **"The bias persisted in the mix studied before May 2025"** may be written only if the W1
   interval contains zero **and** excludes −ψ_PRE (the point estimate on the same sample) in
   the primary specification, E3 and B1.
2. **"The bias reversed"** may be written for a period only if ψ in that period is negative
   with an interval excluding zero under B1. This applies to pooled POST and to each Sports
   window separately. A reversal that appears only when counting back from the close is
   reported as a property of the clock.
3. **The fee result** is the repaired clean-controls estimate. If its interval excludes zero,
   or if either fit in part C has the opposite sign with an interval excluding zero, the
   first paragraph of the report says so.
4. No composition percentage is quoted, as rule D of Addendum 7 decided.

**The reference in Addendum 7, E.4.** It exists: Darsh Shah, "Why the Last Trade Is the Wrong
Price: Measuring Favorite-Longshot Bias on Kalshi", 14 October 2026, SSRN 7658058, full text at
Zenodo record 23383771. How it treats early closing, and which prices it recommends, is noted
in the report.

#### Addendum 8, note of 2026-12-26 (before items 2 and 3 were computed)

Added on request after Addendum 8 was pushed and before any of its parts had produced an
estimate. **Known when written:** everything in `decomposition_v2.json`, which includes the
category slopes in both periods, ψ_POST at the PRE mix, and ψ on day 0 alone (+0.0311 PRE,
+0.0251 POST) and on days 1–10 (+0.0214, −0.0242). Item 1 therefore restates known numbers for
the Addendum 7 specifications; it is new only for B1.

1. **Part D also reports the level**, not only the change: ψ_POST on rows reweighted to the PRE
   mix (`psi_post_premix`) with its interval, for every specification and for B1 at 24 and 72
   hours. "Did not change" is weaker than it sounds: the primary W1 interval,
   [−0.0152, +0.0142], also allows a fall of more than half of ψ_PRE.

2. **What day 0 measures.** If the outcome is known and the price stands at 1c or 99c, (Y−P) is
   −1c at P = 1 and +1c at P = 99, so ψ = 2/98 = **+0.0204** with no bias in anybody's beliefs.
   For day-0 prices, by period: the share at ≤2c or ≥98c; the share of those that agree with the
   outcome; ψ on those prices alone; and ψ on prices from 5c to 95c. Fixed reading: the
   mechanical account explains +0.0251 if ψ on the extreme prices is within 0.005 of +0.0204
   **and** ψ at 5–95c is not positive with an interval excluding zero. If the second fails, day 0
   also carries ordinary bias and the account is partial.

3. **Change in ψ by category**, for the six categories with at least 300 events in both periods
   (Sports, Entertainment, Climate and Weather, Politics, Economics, Financials), with
   event-bootstrap intervals (999 draws, seed 20261226), in the primary specification, E4a and B1
   at 24 hours. **Descriptive**: six categories by three specifications, no correction for
   multiple comparisons, no reading rule attached.

4. **E1 intervals not to be quoted.** Calendar 2024 holds one Sports event. It is absent from
   e⁻¹ ≈ 37% of bootstrap draws, and in those Sports leaves the common set. The E1 intervals for
   ψ_POST(common), E_post, A_common, C1, C2, W2, C_mid and W_mid mix two different definitions and
   are withdrawn. W1 and ψ_POST(PRE mix) are almost unaffected, because Sports has almost no weight
   at the 2024 mix. `decomposition_v2.md` is corrected accordingly, with a dated note.

5. **"The market as a whole is unbiased" is not to be written.** ψ_POST near zero is the sum of a
   positive slope on day 0 and a negative one on days 1–10.

B2 coverage: the bulk endpoint answers for archived markets, so all in-scope contracts are fetched
and no sample is drawn.

### Addendum 9 — third and last pass: a scheduled clock, and a price without bounce (2026-12-26, UTC)

**Status: post hoc, and the last analysis pass.** Whatever it returns, no further specification
is added before the paper is rewritten. Everything in `reports/r2/second_pass.json` was known
when this was written. What is fixed here, before any number in parts A to D exists, is the
specification and the reading rules. Results go to `reports/r2/third_pass.json` and `.md`. The
locked files, the paper, the README and the SSRN text are not changed.

**What is already known, so that nobody reads it as a prediction.**

| Prices | ψ_PRE | ψ_POST | Sports PRE | Sports POST |
|---|---|---|---|---|
| All (primary) | +0.0254 | +0.0017 | +0.074 | +0.002 |
| Without day 0 (E4a) | +0.0214 | −0.0242 | +0.104 | −0.040 |
| 24h before close (E4b) | +0.0108 | −0.0373 | +0.056 | −0.034 |
| 24h after open (B1) | −0.0278 | −0.0523 | +0.039 | −0.047 |
| 72h after open | −0.0103 | −0.0481 | +0.070 | −0.038 |

- **S1 below will be close to E4b.** The median contract closes 8.0 hours before
  `expected_expiration_time` in PRE and 0.8 hours before it in POST, so 24 hours before the
  scheduled time is often nearly 24 hours before the close.
- **S1 and S2 differ by the contracts that closed early**: 8.4% in PRE and 12.1% in POST, with YES
  rates of 42.9% and 31.1% against 25.1% and 39.1% for the rest.
- **The clean-controls fee estimate** is +0.0020 [−0.0103, +0.0143] on all prices, and includes zero
  without day 0 and at 24h after open.
- **The event study** on the repaired panel: joint post-treatment p = 0.0065, against 0.021 before the
  repair. The mean of the ten post-treatment coefficients is −0.0303; the mean of the pre-treatment
  ones, with the omitted month counted as zero, is −0.0302. Only the standard error of their
  difference is unknown.
- **δ̄_pub** on the repaired panel is −0.0351 [−0.0694, −0.0008]. By lookback day it is positive at
  days 2, 3 and 4 and negative at the others, so its value without day 0 is partly known.

**What the scheduled field is.** pm-calibration (github.com/PDiTO/pm-calibration, 2026) reports that
Kalshi's `expected_expiration_time` is unreliable as a schedule: "sometimes the deadline plus a
settlement buffer", and for games the start plus three hours. Part A is therefore a clock set by
Kalshi's published schedule, not by the event. We hold only the field's last value; a postponed
game may have had an earlier one.

#### A — a clock set by the schedule

`t_S = expected_expiration_time − 24h`. Price: the last trade at or before `t_S`, for contracts with
`open_time ≤ t_S`. Repaired panel; same bootstrap as before (999 event draws, seed 20261226); the
same quantities as B1 of Addendum 8, plus the Sports windows.

**First check: is the field rewritten when a market closes early?** The share of early-closed
contracts whose field equals `close_time` within one minute. Addendum 8's definition of "closed
early" cannot be used here, because it is a gap of more than 24 hours between those same two
fields and would return zero by construction. Two definitions that do not touch the field:

- the close falls on a second other than :00, so an event and not a timetable closed the market
  (known from the second pass: 0.1% on all contracts together);
- the close is more than 24 hours before `latest_expiration_time`.

If either share is above 5% in either period, the report says so and treats part A as another
clock set by the close.

- **S1**: contracts still open at `t_S`. This drops contracts partly because of their outcome.
- **S2**: all contracts, with the last trade before the close for those already closed. This
  includes prices set after the outcome.

Reported: how many contracts separate the two, and their YES rate. **A sign is read from part A
only if the S1 and S2 point estimates have the same sign**, and it is called distinguishable from
zero only if both intervals exclude zero.

#### B — is the negative slope noise?

A last trade sits at the bid or the ask. Error of that kind in P makes ψ negative with no bias in
beliefs: ψ falls by the share of Var(P) that is error. With prices spread by 25 to 30 cents, an
error of 4 to 7 cents is enough to produce −0.024 to −0.052.

**B1, a two-sided price.** For each contract, the average of the YES price of the last trade with a
YES taker and of the last with a NO taker (`taker_outcome_side`), each at or before the clock.
Clocks: 24h after open, and S1. On the contracts that have both sides:

- ψ from the last trade, ψ from the two-sided price, and the paired difference (two-sided minus last
  trade) with an event-bootstrap interval, by period, pooled and for Sports. Both prices are
  computed on the same event draws;
- Var(P) for both prices, the mean gap between the two sides (YES-taker price minus NO-taker price),
  and the median age of each trade at the clock.

This price removes the bounce. It does not remove staleness: one of its two trades is always the
older one.

**B2, quotes, on a sample.** 5,000 contracts per period from those that have a last trade 24 hours
after open, allocated to categories in proportion (largest remainder), seed 20261226. The price is
the bid–ask midpoint from the public hourly candlesticks: the last candle ending between the open
and `open + 24h` that carries both a bid and an ask. At no more than 5 requests a second this takes
about 40 minutes, well inside the 10-hour limit. Same table as B1, with the median spread, and the
share of last trades at or above the ask and at or below the bid.

- Main set: a bid of at least 1c and an ask of at most 99c. Kalshi writes a missing bid as 0 and a
  missing ask as 100, and the midpoint of a one-sided book is not a price. Beside it: all quotes, and
  quotes with a spread of at most 10c. Neither carries a reading rule.
- Precision, stated in advance: by the interval widths of B1 the level of ψ on 5,000 contracts will
  be known to about ±0.035. The sample can settle the paired difference; it can hardly settle the
  sign of the level.

The motive is pm-calibration's report that 52% of its Kalshi last-trade rows were at or above the
standing ask. Those rows are markets with no tight quote, not all markets.

#### C — the fee

1. The clean-controls fit on S1.
2. The event study on the repaired panel: mean of the post-treatment slope coefficients minus the mean
   of the pre-treatment ones, the omitted month −1 counted as zero, with a standard error from the
   full covariance matrix. The joint test compares each month with month −1 alone, and month −1 is a
   high one.

#### D — the publication contrast

δ̄_pub with its interval and label on the repaired data, on three clocks: without day 0, 24h after
open, and S1. The estimator, the frozen 2024 weights and the independence assumption are those of the
locked run. The label compares δ̄_pub with −ψ̄_R1, so ψ̄_R1 is recomputed on the same prices; where it
is not positive there is no favorite–longshot bias to persist or vanish, and no label is given.

#### Reading rules

1. Every sentence about ψ names its clock and its price. "Kalshi prices show a favorite–longshot
   bias" without a clock is not written.
2. **"The negative slope is noise"** only if ψ from the two-sided price has an interval that contains
   zero or lies above it, **and** the paired difference is positive with an interval excluding zero.
   **"The negative slope is not noise"** only if ψ from the two-sided price is still negative with an
   interval excluding zero. Otherwise it is not resolved. Read per period and clock, and only where ψ
   from the last trade is itself negative with an interval excluding zero on the same contracts. The
   rule is bound to the two-sided price; if the quotes disagree with it, that is stated.
3. **"The slope in Sports fell after May 2025"** only if the change is negative with an interval
   excluding zero on S1 and with the two-sided price at 24h after open. It already holds in the
   primary specification, E4a and B1 at 24h. Because of part A's own rule, the change must also be
   negative on S2.
4. **Fee**: "no detectable effect" stands if the interval on S1 contains zero. The bounds are quoted
   with it.
5. **Publication**: both labels are reported, "indeterminate" before the repair and "vanished" after.
   The escalation trigger in §5 now fires on δ̄_pub by its letter. **We do not act on it unless part D
   confirms it**, because the interval excludes zero by 0.0008, it is counted from the close, and it
   fails §2.6's horizon check. It becomes a finding only if the interval lies below zero on all three
   clocks in part D.
6. No composition percentage.

**A limit that nothing in this pass addresses.** The study keeps contracts with at least $1,000 of
volume over their whole life, and that volume is measured after the price. pm-calibration reports that
a $10,000 lifetime floor alone lowers its logistic slope on Kalshi from 1.06 to 0.72, which is the
direction of a negative ψ. So "not noise" under rule 2 does not mean the slope is in beliefs: selection
on later volume is a third account. It is stated in the report as a limitation and not tested, because
this is the last pass.

#### Addendum 9, note of 2026-12-26 (after parts A, B1, C and D; before the quotes were analyzed)

**The two-sided price has a flaw that Addendum 9 missed.** It averages an older price and a newer
one. If both are calibrated, their average is not: with a price change of variance s between them,
ψ of the average is (s/4) / Var(average), which is positive with no bias in either price. So where
ψ from the last trade is pushed down by the bounce, ψ from the two-sided price is pushed up by the
averaging. The size is bounded by data already in part B1: if the whole gap between the two sides
were movement and none of it spread, the push would be at most +0.040 PRE and +0.038 POST at 24
hours after open, and +0.037 and +0.024 on S1. The estimates known when this was written are +0.0195,
+0.0267, +0.0206 and +0.0247. **Each lies below its bound, or within 0.001 of it on S1 in POST, so
the positive sign of ψ from the two-sided price is not evidence of a favorite–longshot bias.** The
bound has been added to the output.

Rule 2 is applied as written and its outcome reported, with this flaw beside it. The quoted midpoint
of part B2 has neither problem: its bid and ask are from the same moment. So the clause in rule 2 on
quotes that disagree is made checkable: on the sampled contracts that have both prices, ψ from the
two-sided price is compared with ψ from the midpoint, on the same draws. No quote had been analyzed
when this was written; the download was still running. This adds no new estimate of the bias and no
new rule.

### Addendum 10 — the clean-controls fit is not a difference-in-differences (2026-12-26, UTC)

**Status: a correction of a mislabeled estimator, not a new pass.** Addendum 9 was the last analysis
pass, and this does not reopen it. The regression used below was written down in Addendum 3, before
any later-period estimate, and has been in the code since. What changes is which of its two fits may
be called an effect of the fee.

**What is wrong.** `fit_did(clean_controls=True)` keeps a row only if its series is charged on the day
the contract closed or is never charged at all. That drops every price a charged series has outside
its fee period. With those rows gone, `Ever` and `Now` are the same column, so the code also omits the
`Ever` terms. What is left is the slope of charged series minus the slope of never-charged series in
the same months. Any permanent difference between the two groups is counted as an effect of the fee.
Checked in `r2/did.py`, and in the numbers: on the repaired panel δ_E = −0.0127 and δ = +0.0145 in the
full regression add up to +0.0019, and the clean-controls fit gives +0.0020. In the locked run they are
−0.0130 and +0.0113, which add up to −0.0017, against −0.0016.

Addendum 3 said that on disagreement the clean-controls estimate is the one reported. **We depart from
that**, because the fit does not estimate the effect. It is called the **within-month contrast** from
here on. The full regression, called TWFE in the code, is the difference-in-differences.

**What this withdraws.** The headline fee estimate of the first version of the paper; reading rule 3 of
Addendum 8 ("the fee result is the repaired clean-controls estimate") and rule 4 of Addendum 9. Both
rules were applied as written, and their outcomes stay on record as statements about the contrast.

**What is already known.**

| Estimate, repaired panel | Value |
|---|---|
| TWFE, all prices | +0.0145 [−0.0106, +0.0397] |
| Event study, mean after minus mean before | −0.0002 [−0.0446, +0.0443] |
| Within-month contrast, all prices | +0.0020 [−0.0103, +0.0143] |
| Within-month contrast, without lookback day 0 | +0.0155 [−0.0050, +0.0361] |
| Within-month contrast, 24h after open | +0.0075 [−0.0138, +0.0289] |
| Within-month contrast, S1 | +0.0244 [+0.0037, +0.0451] |

**What is computed.** `fit_did(clean_controls=False)` on the repaired panel for the three other clocks:
without lookback day 0, 24h after open, and S1. For each, δ and δ_E with standard errors, the number of
rows that are charged, never charged, and from charged series while not charged (the baseline), and the
number of series. The all-prices fit is rerun first and must return the known value.

**How far the charged group is the same before and after.** δ_E is one term for all 98 series, so if the
series that supply the baseline are not the ones that supply the charged prices, the change of mix among
them enters δ. Reported for every clock: how many charged series have any price before their first charged
one, what share of the charged prices comes from those series, and how the baseline rows split into those
before the first charge and those after a series left the list. Descriptive, no rule attached.

**Rule.** All values are reported. An effect of the fee may be claimed only if the TWFE interval excludes
zero with the same sign on all four clocks. Otherwise the text is: the design does not show whether the
fee changed the slope. The all-prices interval includes zero and is already known, so **the condition for a
claim cannot be met**, and the three new fits can only show how far the estimate moves with the clock.

`verdict_lock.json` keeps both fits under the names it was written with. Results go to
`reports/r2/fee_baseline.json` and `.md`.
