"""Build the anonymous archive of code and data for the journal's reviewers.

    python tools/build_review_archive.py                  # dist/review_archive.zip, without prices
    python tools/build_review_archive.py --with-prices    # dist/review_archive_with_prices.zip

**The prices stay out by default.** Kalshi's Developer Agreement (v1.1, section 3.1) lets
nobody share data from its interface without written permission. It was asked for on
1 January 2027. --with-prices is for the day it is given. That archive has its own name, so
that it cannot be sent by mistake, and the journal version then needs another sentence on
the prices (paper_tex.anonymous), which the script says.

The repository carries the author's name, its address and its history, so reviewers of
a double-anonymised journal cannot be sent there. This copies what Paper A rests on, and
only what is on the list below: nothing gets in by being in the repository.

Three things are done to the copy, and the archive's README says so to the reader:

1. The manuscript is the journal version, made by paper_tex.anonymous().
2. Text files go through RULES (names, addresses, commit ids, a local path, other
   projects) and EDITS (single passages, each of which must match exactly once).
3. Addendum 5 of the plan, which is about how and where the work is published, is cut.
   Nothing in the archive may say that a version of the paper is already public.

Then every file is searched for what must not be there, and the archive is written only
if nothing is found. Dates inside the zip are fixed, so the same input gives the same file.
What no search can find is a reader who looks the title up: the preprint is public.
"""

from __future__ import annotations

import hashlib
import io
import re
import subprocess
import sys
import zipfile
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import polars as pl

import paper_tex

OUT = {False: ROOT / "dist" / "review_archive.zip", True: ROOT / "dist" / "review_archive_with_prices.zip"}
TOP = "review_archive"
README = ROOT / "tools" / "review_archive_readme.md"
MANUSCRIPT = "reports/final/paper_a_composition.md"

# From git's index, so a stray file in the working directory cannot slip in.
TRACKED = [
    "LICENSE", "pyproject.toml", "uv.lock", "config.yaml", "src/*", "tests/*", MANUSCRIPT, "reports/final/figures/*.png",
    "data/fees.yaml", "data/frozen_2024_mix.json", "data/category_map_polymarket_kalshi.yaml", "docs/analysis_plan.md", "docs/sources/fees/*",
    "reports/r1/r1_report.json", "reports/r1/sample_checks.json",
    *(f"reports/r2/{n}.json" for n in ("verdict_lock", "event_study", "escalation_run", "decomposition_v2", "second_pass", "third_pass", "fee_baseline")),
    *(f"tools/{n}.py" for n in (
        "paper_a_checks", "reproduce_paper_a", "make_paper_figures", "run_decomposition_v2", "run_second_pass", "run_third_pass", "run_fee_baseline",
        "run_event_study", "measure_r1_sample", "fetch_fee_schedule_history", "fetch_series_fee_catalog", "build_fees_yaml", "fetch_market_timing",
        "fetch_open_quotes")),
]
# These test the repository's own documents, which are not in the archive. The last one names the author.
LEFT_OUT = ["tests/test_doc_links.py", "tests/test_paper_a_checks.py", "tests/test_review_archive.py"]
# Kalshi's data, not in git and only in the archive built --with-prices: one row per contract and moment.
DATA = [
    "pooled_panel.parquet", "panel_24h_before_close.parquet", "market_timing.parquet", "series_fee_catalog.json",
    "second_pass/contracts.parquet", "second_pass/clock_prices.parquet", "third_pass/contracts.parquet", "third_pass/prices.parquet",
    "third_pass/quote_sample.parquet", "third_pass/open_quotes.parquet",
]
TEXT = {".py", ".md", ".json", ".yaml", ".toml", ".lock", ".txt", ""}

RULES: list[tuple[str, str]] = [
    (r"https?://github\.com/Vladosyna/[\w.-]*\w", "address withheld"), (r"kalshi-makers-takers-persistence", "review-archive"),
    (r"D:\\\\Papers\\\\Kalshi replication lab\\\\", ""), (r" \(\"[^\"\n]*[\u0400-\u04ff][^\"\n]*\"\)", ""),
    (r"[Tt]he sibling (?:forecast )?lab's", "another project's"), (r"\bsibling lab's", "another project's"), (r"\bthat lab's", "that project's"),
    (r"\bthe lab's live", "another project's live"),
    (r"the first version of (?:the paper|Paper A)", "an earlier draft"), (r"\b[Pp]aper A\b", "the paper"), (r"\bthe SSRN text\b", "the abstract"),
]
# A phrase may be broken by a line end, in a comment also by the sign that opens the next line.
BREAK = r"(?:[ \t]*\n[ \t]*(?:#|--|>)?[ \t]*| )"
RULES = [(pattern.replace(" ", BREAK), new) for pattern, new in RULES]
# Passages that only make sense beside the posted version. Each must match once.
EDITS: dict[str, list[tuple[str, str]]] = {
    "LICENSE": [(r"Copyright \(c\) 2026 .*", "Copyright (c) 2026 The author")],
    "docs/analysis_plan.md": [
        (r"(?s)### Addendum 5 —.*?(?=### Addendum 6 —)",
         "### Addendum 5 — withheld for review\n\nIt is about submission. It changes no specification, threshold or verdict.\n\n"),
        (r" — the same append-only discipline the sibling lab's `docs/pre_analysis_plan\.md` follows", ""),
        (r"the composition result is wrong as published, and is recomputed", "the composition result is wrong as drafted, and is recomputed"),
        (r"written knowing the published result is wrong", "written knowing the earlier result is wrong"),
        (r"\| within, as published \|", "| within, as drafted |"), (r"\| between, as published \|", "| between, as drafted |"),
        (r"\| \"aggregate\", as published \|", '| "aggregate", as drafted |'), (r"The published total has the wrong sign", "The earlier total has the wrong sign"),
        (r"the published −0\.0033", "the earlier −0.0033"),
    ],
    "tests/test_r2_decomposition_v2.py": [(r"wrong sign, as in the published result", "wrong sign, as in the earlier result")],
    "src/kalshi_mt/r2/did.py": [(r"the first version of\n", "an earlier draft of\n")],
    "tools/run_decomposition_v2.py": [(r"published result was already known to be wrong", "earlier result was already known to be wrong"),
                                      (r"the published total said it rose", "the earlier total said it rose"), (r'against a published "aggregate"', 'against an earlier "aggregate"'),
                                      (r"the README and the SSRN abstract rest on it", "the README and the abstract rest on it")],
    "tools/paper_a_checks.py": [
        (r'(?m)^# The source of a number that stands only in the preprint.*\n', ""), (r'(?m)^PREPRINT_ONLY = .*\n', ""), (r"(?m)^ +add\(.*, PREPRINT_ONLY\)\n", ""),
        (r' and not \(source == PREPRINT_ONLY and "This version replaces" not in md\)', ""),
        (r" The author looked up the\n# SSRN number of the replaced version the same day\.", ""), (r', \(r"SSRN 7364100", CHECKED\)', ""),
        (r"\|\\b29 August 2026\\b", ""), (r"plan committed, first version posted, December passes", "plan committed, December passes"),
    ],
}
# What must not be left, in any text file. Commit ids are added from the repository itself.
FORBIDDEN = [*map(re.escape, paper_tex.IDENTIFYING), r"yurch", r"\bvlad\b", r"gmail", r"forecast.lab", r"sibling lab", r"D:\\+Papers", r"C:\\+Users", r"replication lab",
             r"Composition Shift and the", r"first version of (?:the|this) paper", r"Paper [AB]\b", r"29 August|August 29|2026-08-29", r"preprint(?!, arXiv:)", r"this version replaces", r"[\u0400-\u04ff]", r"chengdu",
             r"SSRN(?!(?:,? (?:Working Paper )?|\.)(?:7217640|7658058)\b)",  # other than the two papers cited by number
             r"as in the published result", r"\b(?:we|was|been|already) posted\b"]
WORDS = ("Yurchyna", "yurchina", "Vladyslav", "Vladosyna", "Kalshi replication lab", "\\Vlad\\", "/Vlad/", "7364100")
RAW = [w.encode(e) for w in WORDS for e in ("utf-8", "utf-16-le")]
NAMES = re.compile("|".join(map(re.escape, WORDS)), re.I)


def git(*args: str) -> list[str]:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.split()


def withhold_commits(text: str, commits: set[str]) -> str:
    return re.sub(r"\b[0-9a-f]{7,40}\b", lambda m: "commit id withheld" if m.group(0)[:7] in commits else m.group(0), text)


def anonymised(name: str, text: str, commits: set[str]) -> str:
    if name == MANUSCRIPT:
        return paper_tex.anonymous(text)
    for pattern, new in EDITS.get(name, []):
        text, n = re.subn(pattern, lambda _, new=new: new, text)
        if n != 1:
            raise SystemExit(f"{name}: expected one match for {pattern!r}, found {n}")
    for pattern, new in RULES:
        text = re.sub(pattern, new, text)
    return withhold_commits(text, commits)


def traces(name: str, content: bytes, commits: set[str]) -> list[str]:
    """What is left that could name the author."""
    if name.endswith(".parquet"):  # compressed, so the bytes show nothing: read the text columns
        table = pl.read_parquet(io.BytesIO(content))
        cells = (v for c, t in table.schema.items() if t == pl.String for v in table[c].unique().drop_nulls())
        return [f"{name}: {v!r}" for v in cells if NAMES.search(v)]
    if Path(name).suffix not in TEXT:
        return [f"{name}: {w!r}" for w in RAW if w in content]
    text = re.sub(BREAK, " ", content.decode("utf-8"))  # so that a phrase cannot hide in a line end
    bad = [f"{name}: {m.group(0)!r} in {text[max(0, m.start() - 50):m.end() + 50]!r}" for p in FORBIDDEN for m in re.finditer(p, text, re.I)]
    return bad + [f"{name}: commit {m}" for m in re.findall(r"\b[0-9a-f]{7,40}\b", text) if m[:7] in commits]


def readme(with_prices: bool) -> str:
    """The template without the passages that are for the other archive."""
    other = "without prices" if with_prices else "with prices"
    text = re.sub(rf"(?s)<!-- {other} -->\n.*?<!-- end -->\n", "", README.read_text(encoding="utf-8"))
    return re.sub(r"<!-- (?:with prices|without prices|end) -->\n", "", text)


def wanted(with_prices: bool) -> list[str]:
    names = [f for f in git("ls-files") if any(fnmatch(f, p) for p in TRACKED) and f not in LEFT_OUT]
    unused = [p for p in TRACKED if not any(fnmatch(f, p) for f in names)]
    if unused:
        raise SystemExit(f"on the list but not in git: {unused}")
    return [*names, *(f"data/{d}" for d in DATA if with_prices)]


def collect(with_prices: bool) -> dict[str, bytes]:
    if git("rev-parse", "--is-shallow-repository") != ["false"]:
        raise SystemExit("a shallow clone does not know all commit ids, so they could not be removed")
    commits = {c[:7] for c in git("rev-list", "--all")}
    files = {"README.md": readme(with_prices).encode()}
    for name in wanted(with_prices):
        content = (ROOT / name).read_bytes()
        if Path(name).suffix in TEXT:
            content = anonymised(name, content.decode("utf-8").replace("\r\n", "\n"), commits).encode()
        files[name] = content
    left = [t for name, content in files.items() for t in traces(name, content, commits)]
    if left:
        raise SystemExit("not written, the author could be recognised:\n  " + "\n  ".join(left))
    return files


def write(files: dict[str, bytes], out: Path) -> str:
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w") as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{TOP}/{name}", date_time=(2027, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.create_system = 3  # the same on every system
            packed = Path(name).suffix in (".parquet", ".png", ".pdf")
            z.writestr(info, files[name], zipfile.ZIP_STORED if packed else zipfile.ZIP_DEFLATED, None if packed else 9)
    return hashlib.sha256(out.read_bytes()).hexdigest()


if __name__ == "__main__":
    prices = "--with-prices" in sys.argv
    found, out = collect(prices), OUT[prices]
    digest = write(found, out)
    print(f"written {out.relative_to(ROOT).as_posix()}: {len(found)} files, {out.stat().st_size / 1e6:.1f} MB\nsha256 {digest}")
    if prices and b"not the prices themselves" in found[MANUSCRIPT]:
        print("NOT READY TO SEND: the manuscript in it still says that the prices are held back. "
              "Change that sentence in paper_tex.anonymous(), build the PDF, then run this again.")
