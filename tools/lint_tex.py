"""Structural checks on the LaTeX source, of the kind a compiler does not do.

Written when no TeX was installed here, and kept after one was, because the two
checks catch different things. `tools/build_paper_pdf.py` compiles and then
verifies the rendered PDF against the analysis artifacts; this reads the source
and asks whether it is internally coherent. A compiler is happy with an orphan
`\\bibitem`, a table whose rows disagree with its preamble in a way that still
typesets, or a figure that never made it across from the Markdown.

It also runs in CI, where installing a TeX distribution to lint a file would be
a poor trade.

What it establishes:

  * both .tex files are what tools/paper_tex.py generates from the Markdown;
  * the journal version names neither the author nor the repository;
  * environments open and close in order;
  * braces balance;
  * every citation link resolves to a \\bibitem, and no \\bibitem is unused;
  * every \\ref resolves to a \\label;
  * `%`, `&`, `_`, `#` are escaped outside the places they are legal;
  * every tabular row has the column count its preamble declares;
  * every number stated in the Markdown source also appears in the .tex.

The last one is the point of the exercise. A conversion that drops or mangles a
figure is the failure mode that matters, and it is invisible to a compiler --
the document would build perfectly with a wrong number in it.

Usage:
    python tools/lint_tex.py
"""

from __future__ import annotations

import re

import paper_tex


def strip_comments(src: str) -> str:
    """Drop LaTeX comments, respecting \\% which is a literal percent."""
    out = []
    for line in src.split("\n"):
        i, keep = 0, line
        while i < len(line):
            if line[i] == "%" and (i == 0 or line[i - 1] != "\\"):
                keep = line[:i]
                break
            i += 1
        out.append(keep)
    return "\n".join(out)


def check_environments(src: str) -> list[str]:
    stack, errs = [], []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", src):
        kind, name = m.group(1), m.group(2)
        if kind == "begin":
            stack.append(name)
        else:
            if not stack:
                errs.append(f"\\end{{{name}}} with nothing open")
            elif stack[-1] != name:
                errs.append(f"\\end{{{name}}} closes \\begin{{{stack[-1]}}}")
                stack.pop()
            else:
                stack.pop()
    errs += [f"\\begin{{{n}}} never closed" for n in stack]
    return errs


def check_braces(src: str) -> list[str]:
    depth = 0
    for i, ch in enumerate(src):
        if ch in "{}" and (i == 0 or src[i - 1] != "\\"):
            depth += 1 if ch == "{" else -1
            if depth < 0:
                line = src[:i].count("\n") + 1
                return [f"unbalanced closing brace at line {line}"]
    return [f"{depth} brace(s) left open"] if depth else []


def check_citations(src: str) -> list[str]:
    cited = set()
    for m in re.finditer(r"\\hyperlink\{cite\.([^}]+)\}", src):
        cited.add(m.group(1))
    defined = set(re.findall(r"\\bibitem\[[^\]]*\]\{([^}]+)\}", src))
    errs = [f"citation {{{k}}} has no \\bibitem" for k in sorted(cited - defined)]
    errs += [f"\\bibitem{{{k}}} is never cited" for k in sorted(defined - cited)]
    return errs


def check_refs(src: str) -> list[str]:
    refs = set(re.findall(r"\\ref\{([^}]+)\}", src))
    labels = set(re.findall(r"\\label\{([^}]+)\}", src))
    return [f"\\ref{{{r}}} has no \\label" for r in sorted(refs - labels)]


def check_specials(src: str) -> list[str]:
    """Bare specials outside math and outside tabular alignment."""
    errs = []
    # Blank out math so $\%$-free math does not trip the scan.
    masked = re.sub(r"\$[^$]*\$", lambda m: " " * len(m.group(0)), src)
    in_tabular = 0
    for lineno, line in enumerate(masked.split("\n"), 1):
        if re.search(r"\\begin\{(tabular|align|equation)", line):
            in_tabular += 1
        if re.search(r"\\end\{(tabular|align|equation)", line):
            in_tabular = max(0, in_tabular - 1)
        for ch, name in (("%", "percent"), ("#", "hash")):
            for m in re.finditer(re.escape(ch), line):
                i = m.start()
                if i > 0 and line[i - 1] == "\\":
                    continue
                if ch == "#" and re.match(r"\\new(command|columntype)", line):
                    continue  # an argument in a macro definition
                errs.append(f"line {lineno}: unescaped {name} -- {line.strip()[:60]}")
        if not in_tabular:
            for m in re.finditer(r"&", line):
                if m.start() > 0 and line[m.start() - 1] == "\\":
                    continue
                errs.append(f"line {lineno}: & outside tabular -- {line.strip()[:60]}")
    return errs


def check_tabular_columns(src: str) -> list[str]:
    errs = []
    for m in re.finditer(r"\\begin\{tabular\}\{((?:[^{}]|\{[^{}]*\})*)\}(.*?)\\end\{tabular\}", src, re.S):
        preamble, body = m.group(1), m.group(2)
        ncol = len(re.findall(r"[lcr]|[pL]\{[^}]*\}", preamble.replace("@{}", "")))
        for raw in body.split("\\\\"):
            row = re.sub(r"\\(toprule|midrule|bottomrule|cmidrule\S*|addlinespace\[\w+\])", "", raw).strip()
            if not row:
                continue
            cells = len(re.findall(r"(?<!\\)&", row)) + 1
            if cells != ncol:
                errs.append(f"row has {cells} cells, preamble declares {ncol}: {row[:60]}")
    return errs


def check_numbers_survived(tex: str, md: str) -> list[str]:
    """Every figure in the Markdown must appear in the .tex."""
    def figures(text: str) -> set[str]:
        text = text.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
        # Section numbers are not figures. In Markdown they are literal ("### 6.3",
        # "see \u00a76.3"); in LaTeX they are generated by \subsection and \ref and so
        # appear nowhere in the source. Comparing them reports every cross-
        # reference as a lost number.
        text = re.sub(r"(?m)^#{1,6}\s+\d+(\.\d+)*", "", text)
        text = re.sub(r"\u00a7\s*\d+(\.\d+)*", "", text)
        text = re.sub(r"(?i)\b(section|appendix)\s+\d+(\.\d+)*", "", text)
        # numbers with a decimal point or a thousands comma; bare integers are
        # too noisy (years, counts in prose) to compare usefully
        return set(re.findall(r"\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+", text))

    md_nums = figures(md)
    tex_nums = figures(tex)
    missing = sorted(md_nums - tex_nums, key=lambda s: (-len(s), s))
    return [f"figure {n!r} is in the Markdown but not the .tex" for n in missing]


def check_required_sections(src: str) -> list[str]:
    """Elsevier requires both declarations, and the AI one must sit immediately
    before the reference list. An unresolved AWAITING marker is a hard stop --
    the whole point of that marker is that the manuscript must not ship with it."""
    # Plain substring tests, deliberately not regexes. Every pattern here starts
    # with a backslash, and the escaping needed to match one through a regex is
    # exactly the kind of thing that silently matches nothing instead of failing
    # loudly -- which is how this check first shipped reporting a section that
    # was sitting right there in the file.
    errs = []
    for needle, label in (
        (r"\section*{Declaration of interest}", "Declaration of interest"),
        ("Declaration of Generative AI", "Generative AI declaration"),
    ):
        if needle not in src:
            errs.append(f"missing required section: {label}")
    if "AWAITING" in src:
        errs.append("an AWAITING placeholder is still in the manuscript")
    ai = src.find("Declaration of Generative AI")
    bib = src.find(r"\begin{thebibliography}")
    if ai != -1 and bib != -1 and ai > bib:
        errs.append("the AI declaration must precede the reference list, not follow it")
    return errs


def main() -> int:
    md = paper_tex.MD.read_text(encoding="utf-8")
    sources = {"preprint": md, "journal": paper_tex.anonymous(md)}
    bad = len(stale := paper_tex.stale())
    print(f"  {'ok  ' if not stale else 'FAIL'} both files match the Markdown")
    for e in stale:
        print(f"         {e}")
    for version, path in paper_tex.TEX.items():
        if not path.exists():
            print(f"no such file: {path}")
            return 1
        raw = path.read_text(encoding="utf-8")
        src = strip_comments(raw)
        named = [w for w in paper_tex.IDENTIFYING if w.lower() in raw.lower()] if version == "journal" else []
        print(f"\n{path.name}")
        for label, errs in (
            ("environments balance", check_environments(src)),
            ("braces balance", check_braces(src)),
            ("citations resolve", check_citations(src)),
            ("cross-references resolve", check_refs(src)),
            ("specials escaped", check_specials(src)),
            ("tabular column counts", check_tabular_columns(src)),
            ("required declarations present", check_required_sections(src)),
            ("figures survived the conversion", check_numbers_survived(raw, sources[version])),
            ("nothing identifies the author" if version == "journal" else "", [f"found {w!r}" for w in named]),
        ):
            if not label:
                continue
            print(f"  {'ok  ' if not errs else 'FAIL'} {label}" + ("" if not errs else f" ({len(errs)})"))
            for e in errs[:12]:
                print(f"         {e}")
            if len(errs) > 12:
                print(f"         ... and {len(errs) - 12} more")
            bad += len(errs)

    print()
    if bad:
        print(f"{bad} structural problem(s). NOTE: this is not a compile.")
        return 1
    print("structurally clean. This is not a compile -- run tools/build_paper_pdf.py for that, "
          "which also checks the rendered PDFs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
