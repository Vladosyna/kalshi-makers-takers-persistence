"""Check the numbers in both papers against the artifacts that produced them.

Each check starts from the artifact: it formats the value the way the paper
should show it and looks for that text in the paper. So it fails when the paper
was edited, when an artifact moved underneath it, and when a number was written
that nothing supports.

  Paper A  every table cell, every statement with a number, and then every number
           left over, which must be on a list with a reason. See paper_a_checks.py.
  Paper B  the headline figures, from the list below.

Usage:
    python tools/verify_paper_figures.py            # check, exit 1 on any failure
    python tools/verify_paper_figures.py --list     # show every check and its source
"""

from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path

import paper_a_checks

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PAPER_A = PROJECT_ROOT / "reports" / "final" / "paper_a_composition.md"
PAPER_B = PROJECT_ROOT / "reports" / "final" / "paper_b_replication.md"

R1 = PROJECT_ROOT / "reports" / "r1" / "r1_report.json"
LOCK = PROJECT_ROOT / "reports" / "r2" / "verdict_lock.json"
ESC = PROJECT_ROOT / "reports" / "r2" / "escalation_run.json"


def _load(p: Path) -> dict:
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _text(p: Path) -> str:
    with open(p, encoding="utf-8") as f:
        t = f.read()
    # The drafts use U+2212 MINUS SIGN in prose and U+002D in some tables. Fold
    # every dash-like codepoint to ASCII "-" so a check never fails on typography.
    for ch in ("−", "–", "—", "‐", "‑"):
        t = t.replace(ch, "-")
    return unicodedata.normalize("NFC", t)


def _norm(s: str) -> str:
    for ch in ("−", "–", "—", "‐", "‑"):
        s = s.replace(ch, "-")
    return s


class Check:
    """One assertion: an artifact value, rendered as the paper should render it."""

    def __init__(self, label, value, fmt, paper=PAPER_B, source=""):
        self.label = label
        self.value = value
        self.fmt = fmt
        self.paper = paper
        self.source = source

    def rendered(self) -> str:
        return _norm(self.fmt(self.value) if callable(self.fmt) else self.fmt.format(self.value))


def build_checks() -> list[Check]:
    """Paper B's figures."""
    r1, lock = _load(R1), _load(LOCK)
    mt = r1["maker_taker_split"]
    wr = r1["win_rate_by_band"]
    fills = sum(e["trade_count"] for e in r1["taker_field_population_by_era"].values())
    c: list[Check] = []

    def b(*args, **kw):
        c.append(Check(*args, paper=PAPER_B, **kw))

    b("B: total fills", fills, "{:,} fills",
      source="r1_report.taker_field_population_by_era (summed)")
    checks = _load(PROJECT_ROOT / "reports" / "r1" / "sample_checks.json")
    sample, look = checks["funnel_earlier_period"], checks["lookback_earlier_period"]
    for label, value in (("contracts at the volume screen", sample["volume"]), ("events at the volume screen", sample["events_at_volume"]),
                         ("removed by the 24-hour screen", sample["under_24h"]), ("no quotes served", sample["no_quotes_served"]),
                         ("spread over 20c", sample["spread_over_20c"]), ("gap in contracts", 46_282 - r1["in_scope_markets"])):
        b(f"B: {label}", value, "{:,}", source="sample_checks.funnel_earlier_period")
    for label, x in (("BDW, Tables 1 and 5", checks["original"]), ("Carry the last price forward", look["carry_forward"]),
                     ("Skip if no trade in the 24 hours", look["skip_if_no_trade_in_24h"]),
                     ("Skip if no trade on that Eastern-time day", look["skip_if_no_trade_that_et_day"])):
        gaps, share = x["gap_share_by_day"][1:10], x["share_by_day"]
        b(f"B: days back, {label[:12]}", f"| {label} | {f'{min(gaps):.1%} to {max(gaps):.1%}' if max(gaps) > 0 else 'none'} | "
          f"{share[1]:.1%} | {share[10]:.1%} | {x['prices_per_contract']:.2f} |", "{}", source="sample_checks.original, lookback_earlier_period")
    first = look["first_rule_of_this_project"]
    b("B: dropped by the first rule", (r1["in_scope_markets"] - first["contracts"], r1["in_scope_markets"], first["share_dropped"]),
      lambda v: f"{v[0]:,} of our {v[1]:,} contracts\n({v[2]:.1%})", source="sample_checks.lookback_earlier_period")
    b("B: in-scope contracts", r1["in_scope_markets"], "{:,}",
      source="r1_report.in_scope_markets")
    b("B: Yes prices", lock["r1_panel_n"], "{:,}", source="verdict_lock.r1_panel_n")
    b("B: doubled prices", lock["r1_panel_n"] * 2, "{:,}",
      source="verdict_lock.r1_panel_n x 2")

    for year in ("2021", "2022", "2023", "2024", "2025"):
        fit = r1["by_year_psi"][year]["fit"]
        b(f"B: psi {year}", fit["psi"], "{:.4f}", source=f"r1_report.by_year_psi.{year}.fit.psi")
        b(f"B: psi {year} se", fit["psi_se"], "{:.4f}",
          source=f"r1_report.by_year_psi.{year}.fit.psi_se")

    b("B: maker return", mt["maker_return"], "{:.2%}",
      source="r1_report.maker_taker_split.maker_return")
    b("B: taker return", mt["taker_return"], "{:.2%}",
      source="r1_report.maker_taker_split.taker_return")
    b("B: maker return >=50c", mt["maker_return_50c_plus"], "+{:.2%}",
      source="r1_report.maker_taker_split.maker_return_50c_plus")
    b("B: maker share 1-10c", mt["maker_share_by_band"]["1-10c"], "{:.1%}",
      source="r1_report.maker_taker_split.maker_share_by_band['1-10c']")
    b("B: maker share 91-99c", mt["maker_share_by_band"]["91-99c"], "{:.1%}",
      source="r1_report.maker_taker_split.maker_share_by_band['91-99c']")

    b("B: win rate 1-10c", wr["1-10c"]["win_rate"], "{:.2%}",
      source="r1_report.win_rate_by_band['1-10c'].win_rate")
    b("B: win rate 91-99c", wr["91-99c"]["win_rate"], "{:.2%}",
      source="r1_report.win_rate_by_band['91-99c'].win_rate")

    rb = r1["returns_by_band"]["1-10c"]
    b("B: bottom-band gross return", rb["mean_gross_return"], "{:.1%}",
      source="r1_report.returns_by_band['1-10c'].mean_gross_return")
    b("B: bottom-band net return", rb["mean_net_return"], "{:.1%}",
      source="r1_report.returns_by_band['1-10c'].mean_net_return")

    cv = r1["clustering_verification"]
    b("B: clustering psi se", cv["one_way_psi_se"], "{:.18f}",
      source="r1_report.clustering_verification.one_way_psi_se")

    return c


def consistency_checks() -> list[tuple[str, bool, str]]:
    """Cross-artifact invariants that no single figure would reveal."""
    esc, fee = _load(ESC), _load(PROJECT_ROOT / "reports" / "r2" / "fee_baseline.json")
    study = _load(PROJECT_ROOT / "reports" / "r2" / "second_pass.json")["event_repaired"]
    out = []

    # Table 8 sets the event-study average beside the difference-in-differences,
    # so both must be fitted on the same prices.
    did = fee["difference_in_differences"]["all_prices"]
    out.append((
        "event study and difference-in-differences share a panel",
        study["n"] == did["n"] and study["n_clusters"] == did["n_clusters"],
        f"event study n={study['n']:,}/{study['n_clusters']:,} clusters vs "
        f"difference-in-differences n={did['n']:,}/{did['n_clusters']:,}",
    ))

    # Addendum 10: only the full regression is a difference-in-differences, and
    # an effect may be claimed only if all four clocks exclude zero.
    out.append((
        "the fee fits keep their baseline, and the rule of Addendum 10 is not met",
        not fee["rule"]["effect_may_be_claimed"]
        and all(not v["clean_controls"] for v in fee["difference_in_differences"].values()),
        f"rule: {fee['rule']}",
    ))

    # Addendum 3 supersedes delta_bar_fee with the series-level DiD. An
    # escalation artifact still keyed on delta_bar_fee is running pre-Addendum-3
    # logic, whatever the code now says.
    escl = esc["escalation"]
    stale = "delta_bar_fee_significant" in escl.get("triggers", [])
    out.append((
        "escalation artifact reflects Addendum 3",
        not stale,
        f"triggers={escl.get('triggers')} escalate={escl.get('escalate')} "
        "-- delta_bar_fee was superseded by the series-level DiD",
    ))

    # Elsevier requires a Declaration of interest and a separate Generative AI
    # declaration, the latter immediately before the reference list. Both papers
    # carried an AWAITING placeholder until 2026-08-28; a placeholder that
    # survives into a submission is worse than no declaration, so it is a check.
    for paper in (PAPER_A, PAPER_B):
        t = _text(paper)
        ai = t.lower().find("\n## declaration of generative ai")  # the journal of Paper A now writes it in lower case
        out.append((
            f"{paper.name}: both declarations present, no placeholder",
            (ai != -1
             and "### Declaration of interest" in t
             and "AWAITING" not in t),
            f"generative-AI={ai != -1} "
            f"interest={'### Declaration of interest' in t} "
            f"placeholder-left={'AWAITING' in t}",
        ))
        refs = t.find("\n## References")
        out.append((
            f"{paper.name}: AI declaration precedes the reference list",
            ai != -1 and refs != -1 and ai < refs,
            f"ai at {ai}, references at {refs}",
        ))

    return out


def main() -> int:
    checks = build_checks()

    if "--list" in sys.argv:
        for frag, source in paper_a_checks.statements(paper_a_checks.Results()):
            print(f"  A  {frag}\n       <- {source}")
        for ch in checks:
            print(f"  {ch.label:34} {ch.rendered():>22}   <- {ch.source}")
        return 0

    a = paper_a_checks.compare()
    listed = dict(a["listed"])
    read, unread, disputed = (listed.pop(k, 0) for k in (paper_a_checks.CHECKED, paper_a_checks.UNCHECKED, paper_a_checks.DISPUTED))
    print(f"{PAPER_A.name}")
    print(f"  {a['tables']} tables rebuilt from the artifacts, {a['cells']} cells compared")
    print(f"  {a['statements']} statements rebuilt from the artifacts, {a['from_artifacts']} numbers in them")
    print("  not results, on a list with a reason: " + ", ".join(f"{n} {k}" for k, n in listed.items()))
    print(f"  from other people's work, read at the source: {read}; not checked: {unread}")
    print(f"  disputed, the sentence does not match our files: {disputed}")
    print(f"  {len(a['errors'])} problem(s)")
    for e in a["errors"]:
        print(f"    FAIL {e}")

    text = _text(PAPER_B)
    failed = [ch for ch in checks if ch.rendered() not in text]
    print(f"\n{PAPER_B.name}\n  figure checks: {len(checks) - len(failed)}/{len(checks)} passed")
    for ch in failed:
        print(f"  MISSING  {ch.label}: artifact says {ch.rendered()!r}, "
              f"not found in {ch.paper.name}")
        print(f"           source: {ch.source}")

    print()
    bad_inv = []
    for label, ok, detail in consistency_checks():
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
        if not ok:
            print(f"       {detail}")
            bad_inv.append(label)

    if a["errors"] or failed or bad_inv:
        print(f"\n{len(a['errors']) + len(failed)} figure(s) and {len(bad_inv)} invariant(s) failed")
        return 1
    print("\nall figures and invariants check out")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
