"""Compile both versions of Paper A, and check what came out.

    python tools/build_paper_pdf.py                 # regenerate, compile, check
    python tools/build_paper_pdf.py --check-only    # check the committed PDFs

The .tex files are written by tools/paper_tex.py from the Markdown. They are
compiled in a scratch directory with the figures beside them, so LaTeX's
auxiliary files never reach the repository.

The check reads the rendered PDF, one step after verify_paper_figures.py: every
number in the Markdown, as often as it stands there, has to be in the PDF. The
journal version must not name the author or the repository in its text, its
links or its metadata.

Requires a TeX installation with elsarticle, lmodern, caption and microtype.
MiKTeX fetches those on first use if AutoInstall is on.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import paper_a_checks
import paper_tex

PASSES = 3  # frontmatter, cross-references, then the page numbers settling
PDF = {k: tex.with_suffix(".pdf") for k, tex in paper_tex.TEX.items()}


def build(version: str) -> str:
    latex = shutil.which("pdflatex")
    if not latex:
        raise SystemExit("pdflatex is not on PATH. Install a TeX distribution (MiKTeX or TeX Live).")
    tex = paper_tex.TEX[version]
    env = {**os.environ, "SOURCE_DATE_EPOCH": str(int(time.time()))}  # dates in UTC: the local zone says where the author is
    with tempfile.TemporaryDirectory(prefix="paper-pdf-") as tmp:
        work = Path(tmp)
        shutil.copy2(tex, work / tex.name)
        shutil.copytree(paper_tex.FINAL / "figures", work / "figures")
        for _ in range(PASSES):
            proc = subprocess.run([latex, "-interaction=nonstopmode", tex.name], cwd=work, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", env=env)
        log = (work / tex.with_suffix(".log").name).read_text(encoding="utf-8", errors="replace")
        errors = [ln for ln in log.split("\n") if ln.startswith("!")]
        built = work / PDF[version].name
        if errors or not built.exists():
            raise SystemExit(f"{tex.name}: " + ("\n".join(errors[:10]) or proc.stdout[-1500:]))
        wide = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt", log)]
        shutil.copy2(built, PDF[version])
    return (f"{PDF[version].name}: {PASSES} passes, undefined references {log.count('undefined')}, "
            f"lines over the margin {len(wide)}" + (f" (worst {max(wide):.1f}pt)" if wide else ""))


def flat(s: str) -> str:
    return " ".join(paper_a_checks.norm(s).replace("\u00a0", " ").split())


def numbers(s: str) -> Counter:
    return Counter(re.findall(r"\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+", s))


def check(version: str) -> list[str]:
    from pypdf import PdfReader

    if not PDF[version].exists():
        return [f"no PDF at {PDF[version]}"]
    if version == "journal" and re.search(rb"D:\d{14}[+-]\d\d'", PDF[version].read_bytes()):
        return ["the journal PDF carries a local time zone"]
    reader = PdfReader(str(PDF[version]))
    text = flat("\n".join(p.extract_text() or "" for p in reader.pages))
    md = paper_tex.MD.read_text(encoding="utf-8")
    if version == "journal":
        md = paper_tex.anonymous(md)
    # Formulas are typeset, not written out; numbers inside them are compared by lint_tex.
    want = numbers(flat(re.sub(r"\$\$.*?\$\$", "", md, flags=re.S)))
    have = numbers(text)
    bad = [f"{n} stands {k} times in the Markdown, {have[n]} times in the PDF" for n, k in want.items() if have[n] < k]
    for needle in ("Declaration of interest", "Declaration of generative AI", "References", "Appendix A"):
        if needle not in text:
            bad.append(f"missing: {needle!r}")
    for needle in ("AWAITING", "??"):
        if needle in text:
            bad.append(f"still there: {needle!r}")

    links = " ".join(str(a.get_object().get("/A", {}).get("/URI", "")) for p in reader.pages for a in p.get("/Annots") or [])
    behind = f"{dict(reader.metadata or {})} {reader.trailer['/Root'].get('/Metadata') and reader.trailer['/Root']['/Metadata'].get_data()!r} {links}"
    everything = f"{text} {behind}".lower()
    named = [w for w in paper_tex.IDENTIFYING if w.lower() in everything]
    if version == "journal":
        bad += [f"identifies the author: {w!r}" for w in named]
    elif "This version replaces a paper posted" not in text or paper_tex.REPOSITORY not in links:
        bad.append("the preprint lost its note on the replaced version or the repository link")
    print(f"  {PDF[version].name}: {len(reader.pages)} pages, {PDF[version].stat().st_size / 1024:.0f} KB, "
          f"{sum(want.values())} numbers looked for, {len(bad)} problem(s)")
    return bad


def main() -> int:
    if "--check-only" not in sys.argv:
        if paper_tex.main():
            return 1
        with ThreadPoolExecutor(2) as pool:
            for line in pool.map(build, paper_tex.TEX):
                print(f"  {line}")
    bad = [f"{v}: {e}" for v in paper_tex.TEX for e in check(v)]
    for b in bad:
        print(f"    FAIL {b}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
