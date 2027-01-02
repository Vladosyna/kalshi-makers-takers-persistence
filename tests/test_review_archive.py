"""The anonymous archive must not name the author, and must say when it would."""

import sys
import zipfile
from fnmatch import fnmatch
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import build_review_archive as archive

COMMITS = {"125eefb"}
NAMES = [f for f in archive.git("ls-files") if any(fnmatch(f, p) for p in archive.TRACKED) and f not in archive.LEFT_OUT]


def read(name: str) -> str:
    return (archive.ROOT / name).read_text(encoding="utf-8")


def test_prices_are_in_the_archive_only_when_asked_for():
    """Kalshi's agreement: no data to others without written permission."""
    without, full = archive.wanted(False), archive.wanted(True)
    assert without == NAMES and not [n for n in without if n.endswith(".parquet") or "series_fee_catalog.json" in n]
    assert sorted(set(full) - set(without)) == sorted(f"data/{d}" for d in archive.DATA) and len(archive.DATA) == 10
    assert archive.OUT[False] != archive.OUT[True]


def test_the_tool_that_recomputes_knows_which_prices_it_needs():
    import reproduce_paper_a as tool
    needed = {p.relative_to(archive.ROOT / "data").as_posix() for p in tool.PRICES}
    assert set(archive.DATA) - needed == {"third_pass/quote_sample.parquet"}  # read only when the quotes are fetched
    assert needed < set(archive.DATA)


@pytest.mark.parametrize("with_prices", [False, True])
def test_the_readme_fits_the_archive(with_prices):
    text = archive.readme(with_prices)
    assert "<!--" not in text and "\n\n\n" not in text
    assert ("**The prices are not in this copy.**" in text) is not with_prices
    assert ("are included for review" in text) is with_prices
    assert all(f"`{d}`" in text for d in archive.DATA)
    assert "`reports/final/`, are not. They are under\n  [CC BY-NC-ND 4.0]" in text  # LICENSE alone would cover the manuscript
    assert ("Neither license covers them." in text) is with_prices
    assert set(archive.re.findall(r"tools/\w+\.py", text)) <= set(NAMES)
    assert archive.traces("README.md", text.encode(), COMMITS) == []


def test_every_file_on_the_list_comes_out_clean():
    texts = [n for n in NAMES if Path(n).suffix in archive.TEXT]
    assert len(texts) > 100
    left = [t for n in texts for t in archive.traces(n, archive.anonymised(n, read(n), COMMITS).encode(), COMMITS)]
    assert left == []


def test_the_files_that_name_the_author_are_not_on_the_list():
    for name in ("CITATION.cff", "README.md", "CLAUDE.md", "reports/final/ssrn_submission_a.md", "reports/final/paper_a_composition.pdf",
                 "reports/final/paper_b_replication.md", "tools/paper_tex.py", "tools/build_review_archive.py"):
        assert (archive.ROOT / name).exists() and name not in NAMES


@pytest.mark.parametrize("text", [
    "by Vladyslav", "see https://github.com/Vladosyna/x", "SSRN 7364100", "pushed (125eefb) first", r'"D:\\Papers\\x"', "the first version of this paper", "время",
    "the README and the\nSSRN text", "# the sibling\n# lab", "SSRN 1234567", "PREPRINT_ONLY",
])
def test_a_trace_is_found(text):
    assert archive.traces("a.md", text.encode(), COMMITS)


def test_a_phrase_broken_by_a_line_end_is_replaced():
    assert archive.anonymised("x.md", "the README and the\nSSRN text are", COMMITS) == "the README and the abstract are"
    assert archive.anonymised("x.py", "# as the sibling\n    # lab's log", COMMITS) == "# as another project's log"


def test_a_name_inside_a_compressed_price_file_is_found():
    buffer = archive.io.BytesIO()
    archive.pl.DataFrame({"ticker": ["KXA", "D:/x/Vladyslav"], "price": [0.5, 0.5]}).write_parquet(buffer)
    assert len(archive.traces("a.parquet", buffer.getvalue(), COMMITS)) == 1


def test_cited_working_papers_may_keep_their_numbers():
    assert archive.traces("x.md", b"Shah (2026, SSRN\n7658058), SSRN Working Paper 7217640.", COMMITS) == []
    assert archive.traces("x.md", b"Preprint, arXiv:2602.19520. https://doi.org/10.2139/ssrn.7217640.", COMMITS) == []
    assert archive.traces("x.md", b"the preprint, and https://doi.org/10.2139/ssrn.1234567.", COMMITS) != []


def test_a_commit_id_is_withheld_and_another_number_is_kept():
    assert archive.anonymised("x.md", "pushed (125eefb), 1746057600", COMMITS) == "pushed (commit id withheld), 1746057600"


def test_numbers_of_the_plan_survive():
    """Only words may change: outside the withheld addendum every number stays."""
    plan = read("docs/analysis_plan.md")
    a, b = plan.index("### Addendum 5 —"), plan.index("### Addendum 6 —")
    new = archive.anonymised("docs/analysis_plan.md", plan, COMMITS)
    numbers = lambda s: archive.re.findall(r"\d+", s)  # noqa: E731
    assert numbers(new) == numbers(plan[:a]) + ["5"] + numbers(plan[b:])


def test_the_same_input_gives_the_same_file(tmp_path):
    files = {"b.md": b"b", "a.parquet": b"a"}
    one, two = archive.write(files, tmp_path / "1.zip"), archive.write(dict(reversed(files.items())), tmp_path / "2.zip")
    assert one == two
    with zipfile.ZipFile(tmp_path / "1.zip") as z:
        assert z.namelist() == ["review_archive/a.parquet", "review_archive/b.md"]
