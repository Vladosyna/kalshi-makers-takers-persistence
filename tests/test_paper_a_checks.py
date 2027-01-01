"""The checks on Paper A must notice what they claim to notice."""

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import paper_a_checks as checks
import paper_tex

MD = checks.PAPER.read_text(encoding="utf-8")


def errors(old: str, new: str) -> str:
    assert MD.count(old) >= 1, f"the test's own text is gone from the paper: {old!r}"
    return "\n".join(checks.compare(MD.replace(old, new, 1))["errors"])


def test_the_paper_as_committed_is_clean():
    assert checks.compare(MD)["errors"] == []


@pytest.mark.parametrize(("old", "new", "expected"), [
    ("+0.029 [−0.007, 0.066]", "+0.028 [−0.007, 0.066]", "Table 8"),
    ("| 118,099 / 787,700 |", "| 118,099 / 787,701 |", "Table 8"),
    ("on 424,646 Kalshi contracts", "on 424,647 Kalshi contracts", "not in the paper"),
    ("## 9. Conclusion\n", "## 9. Conclusion\n\nThe slope was +0.093 in March.\n", "no source for '0.093'"),
    ("(Section 6.2)", "(Section 6.7)", "Section 6.7 does not exist"),
    ("### 5.2 The final trade", "### 5.3 The final trade", "out of order"),
    ("Tables 4, 6, 7 and C1 to C3", "Tables 4, 6, 7 and C1 to C9", "Table C9 does not exist"),
    ("a standard error of 0.001, against", "a standard error of 0.002, against", "not in the paper"),
    ("Page and Clemen (2013)", "Page and Clemen (2014)", "no source for '2014'"),
    ("**Table B2.", "**Table B9.", "a table with no check: B9"),
])
def test_a_change_is_noticed(old, new, expected):
    assert expected in errors(old, new)


def test_the_abstract_keeps_to_the_length_the_journal_asks_for():
    words = MD.split("## Abstract\n")[1].split("**Keywords:**")[0].split()
    assert 100 <= len(words) <= 150


def test_the_ssrn_sheet_carries_the_same_abstract():
    sheet = (checks.PAPER.parent / "ssrn_submission_a.md").read_text(encoding="utf-8")
    assert MD.split("## Abstract\n")[1].split("**Keywords:**")[0].strip() in sheet


def test_the_anonymous_version_is_clean_too():
    assert checks.compare(paper_tex.anonymous(MD))["errors"] == []


def test_tables_of_another_paper_are_not_linked_to_ours():
    assert paper_tex.text("but their Tables 1 and 5 speak").count(r"\ref") == 0
    assert paper_tex.text("but Tables 1 and 5 speak").count(r"\ref") == 2
    assert "their Tables 1 and 5" in MD, "the sentence this test is about is gone"
    for version in paper_tex.TEX.values():
        tex = version.read_text(encoding="utf-8")
        assert "their Tables 1 and 5" in tex
        assert not re.findall(r"(?i)\b(?:their|his)\s+(?:section|table|figure|appendix)\w*[\s~]*\\ref", tex)


def test_the_reference_list_keeps_to_the_style_of_the_journal():
    entries = [e for e in MD.split("\n## References\n")[1].split("\n---\n")[0].split("\n") if e.strip()]
    assert len(entries) == 26
    for e in entries:
        assert re.search(r"^[^()]+ \((?:19|20)\d\d\)\. ", e), e
        if "https://" in e:  # a preprint has a DOI, any other page the day it was read
            assert "https://doi.org/10." in e or re.search(r"Accessed on \d+ [A-Z][a-z]+ \d{4}\.$", e), e
        assert ("arXiv:" in e or "SSRN Working Paper" in e) <= ("https://doi.org/10." in e), e


def test_the_journal_version_says_that_the_prices_are_held_back():
    text = paper_tex.anonymous(MD)
    assert ("An anonymous copy of the code and the results is supplied with the submission. The prices come from Kalshi's public interface. "
            "Kalshi's Developer Agreement requires written permission to share them, which we have requested. Until it is given, the copy "
            "contains the code that collects the prices and not the prices themselves. The repository contains no code that places orders.") in text
    assert "Developer Agreement" not in MD


def test_each_version_has_its_own_keywords():
    here = ["prediction markets", "favorite--longshot bias", "forecast evaluation", "calibration", "microstructure noise", "composition effects"]
    there = ["probability forecasting", "evaluating forecasts", "calibration", "decomposition", "financial markets", "market microstructure"]
    for version, words in {"preprint": here, "journal": there}.items():
        tex = paper_tex.TEX[version].read_text(encoding="utf-8")
        block = tex.split("\\begin{keyword}")[1].split("\\JEL")[0]
        assert [w.strip().replace("–", "--") for w in block.split("\\sep")] == words
        assert "C52 \\sep C53 \\sep G13 \\sep G14" in tex
    sheet = " ".join((checks.PAPER.parent / "ssrn_submission_a.md").read_text(encoding="utf-8").split())
    assert "; ".join(here).replace("--", "–") in sheet


def test_only_the_journal_version_is_double_spaced():
    assert "\\doublespacing" in paper_tex.TEX["journal"].read_text(encoding="utf-8")
    assert "\\doublespacing" not in paper_tex.TEX["preprint"].read_text(encoding="utf-8")


def test_a_row_deleted_from_a_table_is_noticed():
    row = next(ln for ln in MD.split("\n") if ln.startswith("| Weather") or ln.startswith("| Climate and Weather"))
    assert "Table 5" in errors(row + "\n", "")
