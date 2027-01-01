"""Every number in Paper A, against the file it comes from.

Three passes over `reports/final/paper_a_composition.md`:

1. TABLES. Each table is rebuilt from the artifacts, row by row, and compared
   with the paper cell by cell, labels included.
2. TEXT. Each sentence that states a result is rebuilt from the artifacts and
   must be in the paper word for word around its numbers.
3. COVERAGE. Every number left over must be on an explicit list with a reason: a
   filter setting, a date, arithmetic, or somebody else's result. A number that
   is on no list fails the check.

The third pass is the one that finds a number nobody has a source for. Numbers
from other papers have no file here. They were read at the source on 1 January
2027 and are counted apart. A number whose sentence does not match our own files
can be listed as DISPUTED until the sentence is changed; none is now.

Used by tools/verify_paper_figures.py (the Markdown) and tools/build_paper_pdf.py
(the rendered PDF).
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from kalshi_mt.r1.reconcile import BDW_TARGETS
from kalshi_mt.r1.reproduction import BDW_PSI_BY_YEAR
from kalshi_mt.r2.regression import WILD_BOOTSTRAP_CLUSTER_THRESHOLD

PAPER = ROOT / "reports" / "final" / "paper_a_composition.md"
# The source of a number that stands only in the preprint's note on the version it replaces.
PREPRINT_ONLY = "verdict_lock.decomposition.fee, quoted in the note on the replaced version"
# What may stand between the first author and the year: more names, nothing else.
COAUTHORS = r"(?:,? (?:and )?(?:d')?[A-Z][\w'-]+)*(?:'s)?,? ?\(?"
ID = r"(?:[ABC]?\d+(?:\.\d+)?|[ABC]\b)"
# "Table 4", "Sections 1 and 5.1", "Tables 4, 6, 7 and C1 to C3". Not "their Tables 1
# and 5", which are in another paper: no link to ours, and no check that ours exist.
CROSSREF = rf"(?<!\b[Tt]heir )(?<!\b[Hh]is )\b(Section|Table|Figure|Appendix)s? ({ID}(?:(?:, | and | to ){ID}(?![\d,]*\d))*)"
NUMBER = re.compile(r"\d[\d,]*\d(?:\.\d+)?|\d(?:\.\d+)?")


def norm(s: str) -> str:
    for ch in ("−", "–", "—", "‐", "‑"):
        s = s.replace(ch, "-")
    return unicodedata.normalize("NFC", s.replace("*", ""))


# -- rendering, the way the paper writes numbers ------------------------------

def num(x: float, d: int = 3) -> str:
    """0.0145 -> '+0.015'; anything that rounds to zero -> '0.000', unsigned."""
    s = f"{x:+.{d}f}"
    return s[1:] if float(s) == 0 else s


def bound(x: float, d: int = 3) -> str:
    s = f"{x:.{d}f}"
    return s.lstrip("-") if float(s) == 0 else s


def ci(e: dict, lo: str = "ci_lo", hi: str = "ci_hi") -> str:
    return f"[{bound(e[lo])}, {bound(e[hi])}]"


def est(e: dict, key: str = "point") -> str:
    return f"{num(e[key])} {ci(e)}"


def fee(v: dict) -> str:
    return f"{num(v['delta_did'])} {ci(v, 'delta_did_ci_lo', 'delta_did_ci_hi')}"


def pct(x: float, d: int = 0) -> str:
    return f"{100 * x:.{d}f}%"


class Results:
    def __init__(self) -> None:
        load = lambda p: json.loads((ROOT / "reports" / p).read_text(encoding="utf-8"))  # noqa: E731
        self.r1, self.lock = load("r1/r1_report.json"), load("r2/verdict_lock.json")
        self.v2, self.second = load("r2/decomposition_v2.json"), load("r2/second_pass.json")
        self.third, self.fee = load("r2/third_pass.json"), load("r2/fee_baseline.json")
        self.ribbon, self.sample = load("r2/escalation_run.json")["ribbon"], load("r1/sample_checks.json")
        self.fees = yaml.safe_load((ROOT / "data" / "fees.yaml").read_text(encoding="utf-8"))
        self.copies = json.loads((ROOT / "docs/sources/fees/version_history.json").read_text(encoding="utf-8"))
        specs, b1, sched = self.v2["specs"], self.second["b1"], self.third["scheduled"]
        self.main = specs["e3_unmapped_mapped"]
        self.clocks = {
            "Standard sample": specs["primary"], "Prior days 1–10": specs["e4a_no_lookback_day_0"],
            "24h before close": specs["e4b_24h_before_close"],
            "24h before scheduled end, still open": sched["s1"], "24h before scheduled end, all": sched["s2"],
            "72h after open": b1["open_72h"]["decomposition"], "24h after open": b1["open_24h"]["decomposition"],
        }
        self.sports = dict(zip(self.clocks, (self.third["sports"][k] for k in (
            "primary", "e4a_no_lookback_day_0", "e4b_24h_before_close", "s1", "s2", "open_72h", "open_24h")), strict=True))
        self.cats = {c["category"]: c for c in self.main["categories"]}


# -- tables -------------------------------------------------------------------

def tables(r: Results) -> dict[str, list[list[str]]]:
    t: dict[str, list[list[str]]] = {}
    e, same, day0, q = r.main["estimates"], r.second["same_contracts"], r.second["day0"], r.third["quotes"]

    t["2"] = [[label, est(same[k]["pre"], "psi"), est(same[k]["post"], "psi")] for label, k in (
        ("24h after open", "open_24h"), ("24h before close", "24h_before_close"),
        ("Prior days 1–10", "days_1_to_10"), ("Final trade", "day_0"))]

    a, b = day0["pre"], day0["post"]
    t["3"] = [["Final trades", f"{a['n']:,}", f"{b['n']:,}"],
              ["At or below 2c, or at or above 98c", pct(a["share_extreme"], 1), pct(b["share_extreme"], 1)],
              ["Of these, on the side that won", pct(a["share_of_extreme_agreeing"], 2), pct(b["share_of_extreme_agreeing"], 2)],
              *([label, est(a[k], "psi"), est(b[k], "psi")] for label, k in (
                  ("ψ, all final trades", "all"), ("ψ, prices at or beyond 2c and 98c", "extreme"),
                  ("ψ, prices from 5c to 95c", "middle_5_95")))]

    t["4"] = [[label, period, f"{q[k]['last'][p]['n']:,}", est(q[k]["last"][p]), est(q[k]["midpoint"][p]), est(q[k]["difference"][p])]
              for label, k in (("Bid and ask both present", "both_sides"), ("Spread at most 10c", "spread_10c"),
                               ("All, one-sided books included", "all_quotes"))
              for period, p in (("before", "pre"), ("after", "post"))]

    shown = [c for c in r.main["categories"] if max(c["share_pre"], c["share_post"]) >= 0.01]
    slope = lambda x: "—" if x is None else num(x)  # noqa: E731
    t["5"] = [[c["category"], pct(c["share_pre"], 1), pct(c["share_post"], 1), slope(c["psi_pre"]), slope(c["psi_post"]),
               f"{c['clusters_pre']:,} / {c['clusters_post']:,}"] for c in sorted(shown, key=lambda c: -c["share_post"])]

    t["6"] = [["Mix changes at the slopes seen after May 2025", est(e["C1"]), est(e["W1"])],
              ["Mix changes at the slopes seen before", est(e["C2"]), est(e["W2"])]]

    literal = ["persisted", "persisted", "strengthened", "appeared", "appeared", "never there", "never there"]
    t["7"] = []
    for (clock, spec), word in zip(r.clocks.items(), literal, strict=True):
        x = e if clock == "Standard sample" else spec["estimates"]
        t["7"].append([clock, est(x["psi_pre"]), num(x["psi_post"]["point"]), est(x["psi_post_premix"]), est(x["W1"]), word])
        gone, pre, held = x["W1"]["ci_lo"] > 0, x["psi_pre"], x["psi_post_premix"]
        reading = ("strengthened" if gone and pre["point"] > 0 else "appeared" if gone and held["ci_lo"] > 0
                   else "persisted" if pre["ci_lo"] > 0 and held["ci_lo"] > 0 else "never there")
        if reading != word:
            raise SystemExit(f"Table 7, {clock}: the estimates now read {reading!r}, the paper says {word!r}")

    did, contrast, ev = r.fee["difference_in_differences"], r.fee["within_month_contrast"], r.third["event_contrast"]
    names = {"all_prices": "standard sample", "no_day_0": "prior days 1–10", "open_24h": "24h after open",
             "s1": "24h before scheduled end, still open"}
    t["8"] = [[f"Difference-in-differences, {n}", fee(did[k]), f"{did[k]['n_treated_obs']:,} / {did[k]['n_control_obs']:,}"]
              for k, n in names.items()]
    t["8"].append(["Event-study average, standard sample", est(ev), "same prices"])
    t["8"] += [[f"Within-month contrast, {n}", fee(contrast[k]),
                f"{contrast[k]['n_treated_obs']:,} / {contrast[k]['n_control_obs']:,}"] for k, n in names.items()]

    pub, chk = r.third["publication"], r.second["lock_checks"]
    stored, repaired = (chk[k]["delta_bar"]["publication"] for k in ("stored", "repaired"))
    before = pub["all_prices"]["psi_bar_r1"]
    t["B1"] = [["Standard sample, before the repair", est(stored, "delta_bar"), num(before)],
               ["Standard sample, after the repair", est(repaired, "delta_bar"), num(before)],
               *([n, est(pub[k], "delta_bar"), num(pub[k]["psi_bar_r1"])] for n, k in (
                   ("Prior days 1–10", "no_day_0"), ("24h after open", "open_24h"),
                   ("24h before scheduled end, still open", "s1")))]

    s = r.second["event_repaired"]
    label = lambda k: {-6: "-6 and earlier", 9: "+9 and later", 0: "0"}.get(k, f"{k:+d}")  # noqa: E731
    t["B2"] = [["-1", "reference", ""] if k == -1 else
               [label(k), num(s["coefficients"][str(k)]), f"[{bound(s['ci_lo'][str(k)])}, {bound(s['ci_hi'][str(k)])}]"]
               for k in range(-6, 10)]

    t["C1"] = [[clock, f"{x['n_pre']:,} / {x['n_post']:,}", *(est(x["estimates"][k]) for k in ("psi_pre", "psi_post", "A"))]
               for clock, x in r.clocks.items()]

    two = r.third["two_sided"]
    rows = {**r.sports, "24h after open, two-sided price": two["open_24h"]["two_sided"]["sports"],
            "24h before scheduled end, still open, two-sided price": two["s1"]["two_sided"]["sports"]}
    t["C2"] = [[k, est(x["sports_pre"]), est(x["sports_post"]), est(x["change"]), f"{x['sports_pre']['events']:,}"]
               for k, x in rows.items()]

    pair = lambda x, c, w: f"{num(x[c]['point'])} / {num(x[w]['point'])}"  # noqa: E731
    t["C3"] = []
    for name, k in (("Recovered categories (main text)", "e3_unmapped_mapped"), ("Unrecovered contracts as one category", "primary"),
                    ("Categories under 50 events dropped", "e2_thin_categories_dropped"), ("Earlier period is 2024 only", "e1_pre_is_2024"),
                    ("Prior days 1–10", "e4a_no_lookback_day_0"), ("24h before close", "e4b_24h_before_close")):
        x = r.v2["specs"][k]["estimates"]
        t["C3"].append([name, est(x["A"]), pair(x, "C1", "W1"), "not usable" if k == "e1_pre_is_2024" else pair(x, "C2", "W2")])
    return {k: [[norm(c) for c in row] for row in v] for k, v in t.items()}


# -- text ---------------------------------------------------------------------

def statements(r: Results) -> list[tuple[str, str]]:
    """(fragment, source). Words around a number are kept, so that a number in the
    wrong sentence does not pass."""
    e, day0, same = r.main["estimates"], r.second["day0"], r.second["same_contracts"]
    ck = {k: v["estimates"] for k, v in r.clocks.items()}
    s1, open24 = ck["24h before scheduled end, still open"], ck["24h after open"]
    bdw, filters, s2 = r.sample["original"], r.sample["funnel_earlier_period"], ck["24h before scheduled end, all"]
    std, prior, close24 = ck["Standard sample"], ck["Prior days 1–10"], ck["24h before close"]
    did, con, ev = r.fee["difference_in_differences"], r.fee["within_month_contrast"], r.third["event_contrast"]
    d0, s0, cs1 = did["all_prices"], con["all_prices"], con["s1"]
    lists, sizes = r.fee["printed_lists"], [len(x["maker_series"]) for x in r.copies if x["maker_series"]]
    q, two = r.third["quotes"], r.third["two_sided"]["open_24h"]
    both, book = q["both_sides"], q["both_sides"]["book"]
    n_pre, n_post = day0["pre"]["n"], day0["post"]["n"]
    sp, spc = r.cats["Sports"], r.third["coverage"]
    old = r.lock["decomposition"]["fee"]
    year, mt = r.r1["by_year_psi"], r.r1["maker_taker_split"]
    trades = sum(x["trade_count"] for x in r.r1["taker_field_population_by_era"].values())
    three = ("Climate and Weather", "Financials", "Economics")
    weather = lambda k: next(c["share_pre"] for c in r.clocks[k]["categories"] if c["category"] == "Climate and Weather")  # noqa: E731
    changes = [abs(x["change"]["point"]) for x in r.sports.values()]
    events = [x["sports_pre"]["events"] for x in r.sports.values()]
    study = r.second["event_repaired"]
    before_se = [study["std_errors"][str(k)] for k in range(-6, -1)]
    margin, pub = r.second["margin"]["repaired"], r.third["publication"]
    fin = pub["all_prices"]["categories"]["Financials"]
    assert WILD_BOOTSTRAP_CLUSTER_THRESHOLD == 50, "the note under Table B1"
    chk = r.second["lock_checks"]
    step = chk["repaired"]["delta_bar"]["fee"]
    pubs = [chk[k]["delta_bar"]["publication"] for k in ("stored", "repaired")]
    maker = [x for x in r.fees["schedule"] if x["role"] == "maker" and x["scope"]["kind"] == "series"]
    quad = next(x for x in maker if x["form"] == "quadratic")
    day = lambda iso: f"{int(iso[8:])} {('May', 'June', 'July', 'August', 'September')[int(iso[5:7]) - 5]}"  # noqa: E731
    bounds, shr = r.fees["scope_bounds_post_pdf"], lambda p, k: 1 - both["midpoint"]["var_p"][k] / both["last"]["var_p"][k]
    words = {4: "four", 5: "five", 7: "seven", 10: "ten", 16: "sixteen"}

    # Claims without a number of their own, which the numbers below rest on.
    assert r.v2["specs"]["e1_pre_is_2024"]["categories"][0]["clusters_pre"] == 1, "one sports event in 2024"
    assert fin["weight"] * r.lock["decomposition"]["fee"]["per_category"]["Financials"]["delta_psi_c"] > step["delta_bar"]
    assert min(margin["ribbon"]) > 0
    assert all(did[k]["delta_did_ci_lo"] < 0 < did[k]["delta_did_ci_hi"] for k in did)
    assert all(x["change"]["ci_hi"] < 0 for x in r.sports.values())
    assert all(v["estimates"]["psi_post"]["ci_hi"] < 0 for k, v in r.clocks.items() if k != "Standard sample")

    # The two slopes in the abstract; the rule of Addendum 9 for the scheduled clock.
    assert std["psi_pre"]["ci_lo"] > 0 > open24["psi_pre"]["ci_hi"]
    assert s1["psi_pre"]["ci_hi"] < 0 < s2["psi_pre"]["ci_hi"] and max(s1["psi_post"]["ci_hi"], s2["psi_post"]["ci_hi"]) < 0
    # Section 3: a quarter of the gap, and most of the rest.
    gap = BDW_TARGETS["yes_contracts"] - n_pre
    assert 0.24 < filters["no_quotes_served"] / gap < 0.26
    assert (filters["under_24h"] + filters["spread_over_20c"]) / (gap - filters["no_quotes_served"]) > 0.5
    assert filters["volume"] < BDW_TARGETS["yes_contracts"]
    assert all(round(year[y]["fit"]["psi"], 3) <= BDW_PSI_BY_YEAR[y] for y in year), "the same or smaller in every year"
    assert all(x["psi"] > 0 for x in bdw["table_5"]), "positive on all eleven days"
    # Section 7.3: what the four intervals take in.
    size = std["psi_pre"]["point"]
    assert all(did[k]["delta_did_ci_hi"] > size for k in did)
    assert [k for k in did if did[k]["delta_did_ci_lo"] < -size] == ["open_24h", "s1"]
    assert [k for k in con if con[k]["delta_did_ci_lo"] > 0] == ["s1"]
    assert lists["first_two_lists"]["closed_before"] == "2025-07-08" and lists["through_17_sep"]["closed_before"] == "2025-09-18"

    f: list[tuple[str, str]] = []
    add = lambda text, source: f.append((norm(text), source))  # noqa: E731

    # Head and abstract
    add(f"composition accounted for {pct(old['between'] / old['aggregate'])} of a rise", PREPRINT_ONLY)
    add(f"slope on {n_pre + n_post:,} Kalshi contracts", "second_pass.day0")
    add(f"it is {num(std['psi_pre']['point'])} on the usual sample and {num(open24['psi_pre']['point'])} a day after opening, both distinguishable from zero",
        "decomposition_v2, second_pass.b1")
    assert min(day0[p]["share_extreme"] for p in day0) > 0.5, "most final trades are near 0 or 100"
    add(f"Sports went from {pct(sp['share_pre'])} to {pct(sp['share_post'])} of prices, and the contribution", "decomposition_v2 (e3)")
    # 1. Introduction
    add(f"comparison on {n_pre + n_post:,} contracts under {words[len(r.clocks)]} rules", "second_pass.day0")
    add(f"the slope is {num(std['psi_pre']['point'])} on the sample used in earlier work", "decomposition_v2")
    add(f"It is {num(open24['psi_pre']['point'])} for the last trade 24 hours after the contract opened. Both intervals", "second_pass.b1")
    add(f"on the same {same['open_24h']['pre']['n']:,} contracts, the slope is {num(same['open_24h']['pre']['psi'])} a day after opening and "
        f"{num(same['day_0']['pre']['psi'])} at the final trade", "second_pass.same_contracts")
    add(f"when it was {pct(sp['share_pre'])} of the sample and almost none when it was {pct(sp['share_post'])}", "decomposition_v2 (e3)")
    add(f"revised {words[len(set(sizes)) - 1]} times in four months", "docs/sources/fees/version_history.json")
    add(f"The estimate is {num(d0['delta_did'])} with an interval from {bound(d0['delta_did_ci_lo'])} to {bound(d0['delta_did_ci_hi'])}", "fee_baseline")
    # 2. Related work: our own number only
    assert num(e["psi_post_premix"]["point"]) == "+0.023", "Section 2: the value Gatto reports is the value we find at the earlier mix"
    # 3. Data
    assert trades == r.sample["tape"]["trades"]
    add(f"within {pct(filters['events_at_volume'] / BDW_TARGETS['events'] - 1, 1)} of the published number of events", "sample_checks.funnel")
    assert r.sample["tape"]["sample_contracts"] == n_pre + n_post
    add(f"This leaves {n_pre + n_post:,} contracts with {r.sample['tape']['sample_trades']:,} trades", "second_pass.day0, sample_checks.tape")
    add(f"We call the {n_pre:,} that closed by 30 April 2025", "second_pass.day0")
    add(f"and the {n_post:,} that closed from", "second_pass.day0")
    *first, last = (f"{year[y]['fit']['psi']:.3f}" for y in sorted(year))
    *theirs, their_last = (f"{BDW_PSI_BY_YEAR[y]:.3f}" for y in sorted(year))
    add(f"Ours are {', '.join(first)} and {last} for 2021 to 2025, against {', '.join(theirs)} and {their_last}", "r1_report.by_year_psi; r1/reproduction.py for theirs")
    add(f"Pooled, the slope is {bound(std['psi_pre']['point'])} against", "decomposition_v2")
    add(f"which is {100 * mt['maker_return']:+.2f}% in our data", "r1_report.maker_taker_split")
    add(f"We hold {filters['volume']:,} contracts before applying them", "sample_checks.funnel")
    add(f"is +{mt['maker_return_50c_plus']:.2%} against", "r1_report.maker_taker_split")
    add(f"{n_pre:,} contracts against {BDW_TARGETS['yes_contracts']:,}", "second_pass.day0; r1/reconcile.py for theirs")
    add(f"For {r.v2['unmapped']['contracts']:,} later contracts", "decomposition_v2.unmapped")
    # 4. Measurement
    add(f"with {r.v2['bootstrap']['draws']} draws", "decomposition_v2.bootstrap")
    # Days 1 to 9: on day 10, the last, a contract that reaches it has a price by definition.
    skipped = [g for rule in ("skip_if_no_trade_that_et_day", "skip_if_no_trade_in_24h")
               for g in r.sample["lookback_earlier_period"][rule]["gap_share_by_day"][1:10]]
    assert max(bdw["gap_share_by_day"]) < 0.01
    early, late = r.sample["grid"]["earlier_period"], r.sample["grid"]["later_period"]
    assert early["beyond_1_and_99_cents"] == 0 and (early["final_trades"], late["final_trades"]) == (n_pre, n_post)
    add(f"In the earlier period no price lies beyond 1 or 99 cents. Later some markets trade in steps of a tenth of a cent, and "
        f"{pct(late['final_trades_beyond'] / late['final_trades'], 1)} of final trades lie beyond", "sample_checks.grid")
    add(f"fewer than 1% have no price on that day. In our data skipping would leave {pct(min(skipped))} to {pct(max(skipped))} without one", "sample_checks")
    # 5.1
    add(f"the standard sample gives {est(std['psi_pre'])}", "decomposition_v2")
    add(f"Dropping the final trade leaves {est(prior['psi_pre'])}", "decomposition_v2")
    add(f"before the close the estimate is {num(close24['psi_pre']['point'])} and its interval includes zero", "decomposition_v2")
    add(f"the original reports {bdw['table_5'][1]['psi']:.3f} with a standard error of {bdw['table_5'][1]['se']:.3f} for", "sample_checks.original (their Table 5)")
    add(f"the slope is negative, {est(open24['psi_pre'])}", "second_pass.b1")
    add(f"{est(s1['psi_pre'])} for contracts still open at that moment and {est(s2['psi_pre'])} for all contracts", "third_pass.scheduled")
    add(f"the standard sample gives {est(std['psi_post'])}", "decomposition_v2")
    add(f"a slope of {num(day0['post']['all']['psi'])} on final trades, which are a third of the sample, with one of "
        f"{num(prior['psi_post']['point'])} on the ten days before", "second_pass.day0, decomposition_v2")
    add(f"{same['open_24h']['pre']['n']:,} in the earlier period and {same['open_24h']['post']['n']:,} in the later one. The first", "second_pass.same_contracts")
    # 5.2
    add(f"In the earlier period {pct(day0['pre']['share_extreme'], 1)} of final trades were within two cents of 0 or 100, and in the later one "
        f"{pct(day0['post']['share_extreme'], 1)}. At least {pct(min(day0[p]['share_of_extreme_agreeing'] for p in day0), 2)}", "second_pass.day0")
    ses = [x["se"] for x in bdw["table_5"]]
    add(f"Its slope on final prices is {bdw['table_5'][0]['psi']:.3f} with a standard error of {ses[0]:.3f}, against standard errors of {min(ses[1:]):.3f} to "
        f"{max(ses[1:]):.3f} on the ten days before", "sample_checks.original (their Table 5)")
    add(f"Their slope is {num(day0['post']['extreme']['psi'])} in both periods", "second_pass.day0")
    add(f"Final trades are {pct(n_pre / r.main['n_pre'])} of the standard sample in the earlier period and {pct(n_post / r.main['n_post'])} in the later one",
        "second_pass.day0 over decomposition_v2.n")
    # 5.3
    add(f"We drew {q['sample']['pre']['asked']:,} contracts from each period", "third_pass.quotes.sample")
    add(f"at or above the ask in {pct(book['post']['share_last_at_or_above_ask'])} of cases and at or below the bid in "
        f"{pct(book['post']['share_last_at_or_below_bid'])}. In the earlier period the shares are {pct(book['pre']['share_last_at_or_above_ask'])} and "
        f"{pct(book['pre']['share_last_at_or_below_bid'])}", "third_pass.quotes.both_sides.book")
    add(f"The median spread is {book['post']['median_spread_cents']:.0f} to {book['pre']['median_spread_cents']:.0f} cents and the mean "
        f"{book['post']['mean_spread_cents']:.0f} to {book['pre']['mean_spread_cents']:.0f}", "third_pass.quotes.both_sides.book")
    add(f"moves from {num(both['last']['post']['point'])} to {num(both['midpoint']['post']['point'])}, and the difference of {est(both['difference']['post'])}",
        "third_pass.quotes.both_sides")
    add(f"by {pct(shr('', 'pre'), 1)} in the earlier period and {pct(shr('', 'post'), 1)} in the later one", "third_pass.quotes.both_sides.var_p")
    add(f"It rises by less, {num(both['difference']['pre']['point'])} and {num(both['difference']['post']['point'])}", "third_pass.quotes.both_sides")
    add(f"raises the slope by {est(both['difference']['pre'])} but leaves it at {est(both['midpoint']['pre'])}", "third_pass.quotes.both_sides")
    half = [(both["midpoint"][p]["ci_hi"] - both["midpoint"][p]["ci_lo"]) / 2 for p in ("pre", "post")]
    assert {f"{h:.2f}" for h in half} == {"0.04"}, half
    add(f"about ±{half[0]:.2f} wide, so a bias as large as the {num(std['psi_pre']['point'])} of", "third_pass.quotes.both_sides.midpoint")
    add(f"the earlier slope is still {num(prior['psi_pre']['point'])}", "decomposition_v2")
    # 6
    add(f"Sports went from {pct(sp['share_pre'], 1)} to {pct(sp['share_post'], 1)} of prices, and from "
        f"{pct(spc['pre_sports']['contracts'] / n_pre, 1)} to {pct(spc['post_sports']['contracts'] / n_post, 1)} of contracts", "decomposition_v2 (e3), third_pass.coverage")
    add(f"economic contracts, {pct(sum(r.cats[c]['share_pre'] for c in three))} of prices in the earlier period, fell to "
        f"{pct(sum(r.cats[c]['share_post'] for c in three))}", "decomposition_v2 (e3)")
    add(f"are {pct(r.cats['Climate and Weather']['share_pre'], 1)} of earlier prices in the standard sample, {pct(weather('24h after open'), 1)} at 24 hours "
        f"after opening and {pct(weather('72h after open'), 1)} at 72 hours", "decomposition_v2 (e3), second_pass.b1")
    flip = {"point": -e["A"]["point"], "ci_lo": -e["A"]["ci_hi"], "ci_hi": -e["A"]["ci_lo"]}
    add(f"the slope fell by {bound(flip['point'])} {ci(flip)}", "decomposition_v2 (e3)")
    add(f"account for {bound(-e['E_post']['point'])} of the fall", "decomposition_v2 (e3)")
    add(f"split the change of {num(e['A_common']['point'])} in categories", "decomposition_v2 (e3)")
    add(f"whose slope was {num(sp['psi_pre'])} when it was small and {num(sp['psi_post'])} when it was large", "decomposition_v2 (e3)")
    add(f"It appeared to be a rise of {bound(old['aggregate'])}, and the measured total is a fall of {bound(-e['A']['point'])}", "verdict_lock.decomposition.fee, decomposition_v2 (e3)")
    add(f"the {r.v2['unmapped']['contracts']:,} contracts with a recovered category", "decomposition_v2.unmapped")
    add(f"by between {min(changes):.3f} and {max(changes):.3f}", "third_pass.sports")
    add(f"only {min(events)} to {max(events)} sports events", "third_pass.sports")
    add(f"after opening give {est(both['midpoint']['sports']['sports_post'])}", "third_pass.quotes.both_sides.midpoint.sports")
    # 7
    add(f"{words[len(r.copies)]} dated copies of Kalshi's fee schedule, from July {r.copies[0]['capture'][:4]} to February {r.copies[-1]['capture'][:4]}, and fee data for "
        f"all {lists['series_in_fee_catalog']:,} series", "docs/sources/fees/version_history.json, fee_baseline.printed_lists")
    sz = sorted(set(sizes))
    add(f"From {day(maker[0]['effective_from'])} 2025 the fee applied to a printed list of {sz[0]} series. Later versions of the list had {sz[1]}, {sz[2]}, {sz[3]} and, "
        f"from {day(maker[-1]['effective_from'])} 2025, {sz[4]} series", "docs/sources/fees/version_history.json, data/fees.yaml")
    add(f"Under the first two lists, up to 7 July, the fee reached {pct(lists['first_two_lists']['share_of_markets'], 1)} of the markets that pass our volume and duration filters, and "
        f"{pct(lists['first_two_lists']['share_of_volume'])} of their volume", "fee_baseline.printed_lists")
    add(f"Up to 17 September the shares are {pct(lists['through_17_sep']['share_of_markets'], 1)} and {pct(lists['through_17_sep']['share_of_volume'])}", "fee_baseline.printed_lists")
    add(f"At first it was {100 * maker[0]['rate']:.2f} cents per contract", "data/fees.yaml")
    add(f"we count only the {r.fee['series_after_last_list']} as charged", "fee_baseline.series_after_last_list")
    add(f"on {day(quad['effective_from'])} 2025", "data/fees.yaml")
    add(f"{len(bounds['lower'])} series appear at both ends of the gap and {len(bounds['upper'])} at either end", "data/fees.yaml")
    ds = [did[k]["delta_did"] for k in did]
    add(f"The estimates run from {num(min(ds))} to {num(max(ds))}", "fee_baseline")
    half_width = (ev["ci_hi"] - ev["ci_lo"]) / 2
    add(f"gives an average of {num(ev['point'])} with an interval of ±{half_width:.3f}", "third_pass.event_contrast")
    add(f"On the standard sample it is {fee(s0)}", "fee_baseline")
    add(f"a slope lower by {bound(-d0['delta_ever'])} than the others, and the estimated effect of the fee is {num(d0['delta_did'])}", "fee_baseline")
    add(f"There the contrast is {fee(cs1)}, the only one that excludes zero. Most of it is the difference that existed without the fee, "
        f"{num(did['s1']['delta_ever'])}, and not the estimated effect, {num(did['s1']['delta_did'])}", "fee_baseline")
    base = d0["baseline"]
    add(f"stands for the baseline of {d0['n_treated_series']} series", "fee_baseline")
    add(f"Only {base['series_with_prices_before']} of the {base['charged_series']} have prices from before their first charge. They supply {pct(base['share_from_those_series'])} of the charged", "fee_baseline")
    eco = [x for x in base["by_series"] if x["series_ticker"] in ("KXCPI", "KXCPIYOY", "KXU3", "KXPAYROLLS")]
    add(f"four series on economic releases are {pct(sum(x['before'] for x in eco) / base['baseline_prices'])} of the prices before the fee and "
        f"{pct(sum(x['charged'] for x in eco) / base['charged_prices'])} of those after it", "fee_baseline.baseline.by_series")
    add(f"The {words[study['pretrend_df']]} estimates before the fee, the first of which pools everything six or more months earlier, are jointly "
        f"indistinguishable from the reference month (p = {study['pretrend_p']:.2f})", "second_pass.event_repaired")
    add(f"standard errors of {min(before_se):.3f} to {max(before_se):.3f}", "second_pass.event_repaired")
    add(f"The {words[study['posttrend_df']]} estimates from the first month of the fee on, the last of which pools everything from the ninth month, are jointly "
        f"different from the reference month (p = {study['posttrend_p']:.3f})", "second_pass.event_repaired")
    add(f"the estimates are {num(ev['mean_pre'])} before the fee and {num(ev['mean_post'])} after it", "third_pass.event_contrast")
    # 8
    add(f"24 hours after opening for {q['all_quotes']['contracts']:,} contracts", "third_pass.quotes.all_quotes")
    # Appendices
    kept = next(x["contracts"] for x in r.v2["unmapped"]["by_category"] if x["category_mapped"] == "Sports")
    add(f"leave out {kept:,} sports contracts whose category was recovered; with them the change in the first row is {num(sp['psi_post'] - sp['psi_pre'])}", "decomposition_v2.unmapped, e3")
    push = [two["sides"][p]["averaging_push_at_most"] for p in ("pre", "post")]
    add(f"Its slopes, {num(two['two_sided']['pre']['point'])} in the earlier period and {num(two['two_sided']['post']['point'])} in the later one at 24 hours "
        f"after opening, are within what this would produce at most ({num(push[0])} and {num(push[1])})", "third_pass.two_sided.open_24h")
    add(f"is +{margin['layer_a']:.2%} before fees in the later period, over {margin['n_maker']:,} maker and {margin['n_taker']:,} taker sides", "second_pass.margin")
    add(f"It is +{margin['layer_b']:.2%} net of the fees in force at the time and +{margin['layer_c']:.2%} under", "second_pass.margin")
    add(f"from zero to {max(r.ribbon['rates'])} it falls from +{margin['ribbon'][0]:.2%} to +{margin['ribbon'][-1]:.2%}", "second_pass.margin; rates in escalation_run.ribbon")
    add(f"It gives {est(step, 'delta_bar')}", "second_pass.lock_checks.repaired")
    add(f"upper end of the interval from {num(pubs[0]['ci_hi'])} to {num(pubs[1]['ci_hi'])}", "second_pass.lock_checks")
    add(f"which carry {pct(fin['weight'])} of the weight and have {fin['events_between']} events between the two dates", "third_pass.publication")
    add(f"Joint tests: before, χ²({study['pretrend_df']}) = {study['pretrend_chi2']:.2f}, p = {study['pretrend_p']:.2f}; after, "
        f"χ²({study['posttrend_df']}) = {study['posttrend_chi2']:.2f}, p = {study['posttrend_p']:.3f}", "second_pass.event_repaired")
    return f


# -- numbers with no result file behind them ----------------------------------

SETTING, ARITH, DATE, REF = "setting", "arithmetic", "date", "reference"
# Read at the source on 1 January 2027: BDW's PDF (Tables 1 and 5 and the maker and
# taker returns also by tools/measure_r1_sample.py --pdf), daru.finance, the README
# of pm-calibration, jbecker.dev ("72.1 million trades"). The author looked up the
# SSRN number of the replaced version the same day.
CHECKED = "another source, read there"
UNCHECKED = "another source, NOT checked"
DISPUTED = "DISPUTED: the sentence does not match our files"

CONSTANTS: list[tuple[str, str]] = [
    # filters, clocks, grid: src/kalshi_mt/r1/filters.py, r1/panel.py, tools/run_*_pass.py
    (r"states that filter as \$1,000\. We apply it as 1,000 units", SETTING), (r"at least 24 hours, closed with", SETTING), (r"the 24-hour and spread filters", SETTING),
    (r"spread of at most 20 cents", SETTING), (r"\b(24|72) hours\b", SETTING), (r"\b24h\b|\b72h\b|at 72 hours", SETTING),
    (r"prior days 1-10|Prior days 1-10|\| up to 11 \| no, counts|\| up to 10 \| no$", SETTING), (r"95% interval", SETTING), (r"95% intervals", SETTING),
    (r"at most 10 cents", SETTING), (r"between 5 and 95 cents", SETTING), (r"within two cents of 0 (?:or|and) 100", SETTING),
    (r"at or below 2c, or at or above 98c|50 cents or more", SETTING), (r"at least 1% in either period", SETTING),
    (r"(?:beyond|pass) 1 or 99 cents", SETTING), (r"(?:under|fewer than) 50 events|prices from 5c to 95c", SETTING), (r"\| 1 \| (?:no|partly|yes)$", SETTING),
    (r"equal to 1 if the event happens and 0 if not", ARITH), (r"24 hours after opening for 10,000", SETTING),
    # derivations in Section 4 and Appendix A; recomputed in arithmetic() below
    (r"99 cents if the event happened and 1 cent if it did not", ARITH), (r"is \+1 cent at the high price and -1 cent", ARITH),
    (r"\\frac\{0\.02\}\{0\.98\} = \+0\.0204", ARITH), (r"\{\\mathrm\{Var\}\(P\)\} - 1 =", ARITH),
    (r"about 27 cents, so an error of 4 to 6 cents gives a slope of -0\.02 to -0\.05", ARITH),
    (r"2c/\(1 - 2c\)", ARITH), (r"\(s/4\)", ARITH), (r"P\(1 - P\)", ARITH), (r"χ²", ARITH),
    (r"\\psi\([01s],\s?[01w]\)|ψ\([01],[01]\) - ψ\([01],[01]\)|the change in the slope is ψ\(1,1\) - ψ\(0,0\)", ARITH),
    # dates: sample boundaries (tools/run_decomposition_v2.py), fee dates (data/fees.yaml), git history
    # Sample: BDW's window ends April 2025; ours runs 1 May 2025 to 30 June 2026.
    (r"\b(?:30 )?April 2025\b|\b(?:1 )?May 2025\b|\b(?:30 )?June 2026\b", DATE),
    # Fee schedules: first list, quadratic form, last printed list, list dropped; first and last copy.
    (r"\b13 May 2025\b|\b8 July 2025\b|\b17 September 2025\b|\bOctober 2025\b|\bJuly 2021 to February 2026\b", DATE),
    # The original's first appearance, its pinned version, a related paper's window.
    (r"\b8 September 2025\b|\bto October 2026 for economics\b", DATE),
    # This project: plan committed, first version posted, December passes (git history).
    (r"\b(?:28 )?July 2026\b|\b29 August 2026\b|\bDecember 2026\b", DATE),
    (r"\bIn 2025\b|\bin 2025\b|Kalshi's 2025 maker fee|the 2025 maker fee|survived 2025|before 2025|calendar 2024|the 2024 mix|2024 only|For 2024 the split|2021-2026", DATE),
    (r"\b(?:28 July|27 August|26 December)\b|Date \(2026\)|closed by 30 April|on 8 September|by 17 September", DATE),
    (r"Addendum \d+", REF), (r"SSRN 7364100", CHECKED),
    # other papers' results
    (r"72 million Kalshi trades", CHECKED), (r"a slope of 0\.023 with a standard error of 0\.004 after April 2025", CHECKED),
    (r"he reports 0\.008 \(0\.007\) before and 0\.043 \(0\.006\) after", CHECKED), (r"by the 39,711 contracts in his earlier sample", CHECKED),
    (r"a floor of \$10,000 lowers a related slope on Kalshi from 1\.06 to 0\.72, where 1 means", CHECKED),
    (r"against \+2\.6%", CHECKED), (r"Pooled, the slope is 0\.025 against 0\.034", CHECKED), (r"and -9\.64% in theirs", CHECKED),
    (r"their Tables 1 and 5 speak against it", CHECKED),
    # cross-references and the like
    (CROSSREF, REF),
    (r"C52, C53, G13, G14", REF), (r"^#+ \d+(?:\.\d+)*\.? ", REF), (r"figure\d\.png", REF), (r"^\d\. ", REF),
]


def arithmetic(r: Results) -> list[str]:
    """The worked numbers of Sections 4.3, 4.4 and 8.1."""
    bad = []
    if f"{0.02 / 0.98:+.4f}" != "+0.0204":
        bad.append("4.3: 0.02/0.98")
    if [f"{-(k / 27) ** 2:.2f}" for k in (4, 6)] != ["-0.02", "-0.05"]:
        bad.append("4.4: noise of 4 to 6 cents against a standard deviation of 27")
    for v in ("last", "midpoint"):
        for p in ("pre", "post"):
            sd = r.third["quotes"]["both_sides"][v]["var_p"][p] ** 0.5
            if not 25 <= sd <= 29:
                bad.append(f"4.4: standard deviation of prices, quote sample, {v} {p}: {sd:.1f}, the paper says about 27")
    return bad


def references(md: str) -> list[str]:
    """Every section, table, figure and appendix referred to exists, and the
    headings are numbered without a gap."""
    heads = re.findall(r"(?m)^#{2,3} (\d+(?:\.\d+)?)\.? ", md)
    want, top, low = [], 0, 0
    for h in heads:
        top, low = (top, low + 1) if "." in h else (top + 1, 0)
        want.append(f"{top}.{low}" if low else str(top))
    bad = [] if heads == want else [f"section numbers out of order: {heads}"]
    have = {"Section": set(heads), "Appendix": set(re.findall(r"(?m)^## Appendix ([A-Z])\.", md)),
            "Table": set(re.findall(r"(?m)^\*\*Table ([ABC]?\d+)\.", md)), "Figure": set(re.findall(r"\*\*Figure (\d+)\.", md))}
    for kind, ids in re.findall(CROSSREF, md):
        bad += [f"{kind} {x} does not exist" for x in re.split(r", | and | to ", ids) if x not in have[kind]]
    for kind in ("Table", "Figure"):
        listed = re.findall(rf"\*\*{kind} ([ABC]?\d+)\.", md)
        if len(listed) != len(set(listed)):
            bad.append(f"a {kind.lower()} number is used twice")
    return bad


# -- the comparison -----------------------------------------------------------

def split(md: str) -> tuple[str, dict[str, list[list[str]]], str]:
    """The text without tables, the tables by number, and the reference list."""
    lines, text, found, refs, current, in_refs = md.split("\n"), [], {}, [], None, False
    for ln in lines:
        if ln.startswith("## "):
            in_refs = ln.strip() == "## References"
        if in_refs:
            refs.append(ln)
            continue
        m = re.match(r"\*\*Table ([ABC]?\d+)\.", ln)
        if m:
            current = m.group(1)
        if ln.startswith("|"):
            cells = [norm(c.strip()) for c in ln.strip().strip("|").split("|")]
            if len(ln.strip().strip("|").split("|")) and not all(re.fullmatch(r"-+", c) for c in cells):
                found.setdefault(current, []).append(cells)
            continue
        text.append(ln)
    return norm("\n".join(text)), found, norm("\n".join(refs))


def citations(text: str, refs: str) -> tuple[list[tuple[int, int]], list[str]]:
    """Spans of citation years whose author and year are in the reference list."""
    listed = {(re.split(r"[,(]", ln)[0].strip(), y) for ln in refs.split("\n")
              for y in re.findall(r" \(((?:19|20)\d\d)\)\. ", ln)[:1]}
    spans, used = [], set()
    for m in re.finditer(r"\b(?:19|20)\d\d\b", text):
        before = text[max(0, m.start() - 90): m.start()]
        for name, y in listed:
            tail = re.search(re.escape(name) + COAUTHORS + "$", before)
            if y == m.group(0) and tail:
                spans.append(m.span())
                used.add((name, y))
    return spans, [f"in the reference list but never cited: {n} {y}" for n, y in sorted(listed - used)]


def compare(md: str | None = None) -> dict:
    """Run all three passes. Returns counts and a list of failures."""
    r = Results()
    md = PAPER.read_text(encoding="utf-8") if md is None else md
    text, found, refs = split(md)
    errors: list[str] = arithmetic(r) + references(md)

    cells = 0
    for name, want in tables(r).items():
        have = found.get(name, [])[1:]  # the first row is the header
        if len(have) != len(want):
            errors.append(f"Table {name}: {len(have)} rows in the paper, {len(want)} from the artifacts")
        for h, w in zip(have, want, strict=False):
            cells += len(w)
            errors += [f"Table {name}, row {w[0]!r}: the paper has {a!r}, the artifact gives {b!r}" for a, b in zip(h, w, strict=False) if a != b]
            if len(h) != len(w):
                errors.append(f"Table {name}, row {w[0]!r}: {len(h)} cells, expected {len(w)}")

    covered = [False] * len(text)

    def cover(a: int, b: int) -> None:
        covered[a:b] = [True] * (b - a)

    stated = statements(r)
    for frag, source in stated:
        at = [m.start() for m in re.finditer(re.escape(frag), text)]
        if not at and not (source == PREPRINT_ONLY and "This version replaces" not in md):
            errors.append(f"not in the paper: {frag!r}  <- {source}")
        for i in at:
            cover(i, i + len(frag))

    kinds: dict[str, int] = {}
    # Cross-references, tables of rules and headers are scanned with the text.
    static = "\n".join(" | ".join(row) for k in ("1", "A1", "A2") for row in found.get(k, []))
    heads = "\n".join(" | ".join(found[k][0]) for k in found if k not in ("1", "A1", "A2"))
    rest = "\n" + static + "\n" + heads
    full, covered = text + rest, covered + [False] * len(rest)
    from_artifacts = sum(all(covered[m.start():m.end()]) for m in NUMBER.finditer(full))
    for pattern, kind in CONSTANTS:
        for m in re.finditer(pattern, full, re.M):
            for n in NUMBER.finditer(full, m.start(), m.end()):
                if not all(covered[n.start():n.end()]):
                    kinds[kind] = kinds.get(kind, 0) + 1
            cover(*m.span())
    spans, uncited = citations(full, refs)
    errors += uncited
    for a, b in spans:
        if not all(covered[a:b]):
            kinds["citation year"] = kinds.get("citation year", 0) + 1
        cover(a, b)
    for m in NUMBER.finditer(full):
        if not all(covered[m.start():m.end()]):
            errors.append(f"no source for {m.group(0)!r}: ...{full[max(0, m.start() - 50):m.end() + 40]!r}")

    known = {"2", "3", "4", "5", "6", "7", "8", "B1", "B2", "C1", "C2", "C3", "1", "A1", "A2"}
    errors += [f"a table with no check: {k}" for k in set(found) - known]
    return {"tables": len(tables(r)), "cells": cells, "statements": len(stated), "from_artifacts": from_artifacts,
            "listed": kinds, "errors": errors}


if __name__ == "__main__":
    out = compare()
    print({k: v for k, v in out.items() if k != "errors"})
    print("\n".join(out["errors"]) or "clean")
    raise SystemExit(bool(out["errors"]))
