# Self-referee scorecard — Paper A, first version

> **Superseded, 2026-12-26.** This scores the August 2026 version, "Composition Shift and
> the Measurement of Bias in a Growing Prediction Market". That version's main result, that
> 41% of a rise in the bias was composition, is withdrawn, and its fee estimate was not a
> difference-in-differences. Section numbers, figures and scores below refer to that text and
> say nothing about the current one. The rubric gave methodological rigor 9 out of 10 with both
> errors in place: it reads a paper against itself and does not recompute anything. The answer
> to BDW's sports check described under "Source audit" rested on the withdrawn result.

**2026-08-27.** Paper A (`paper_a_composition.md`) scored against the final
quality gate of `lishix520/academic-paper-skills`
(`composer/references/writing_standards.md`), cloned to
`D:\Papers\tools\academic-paper-skills` at commit c325557 and read as reference
material only — it is not installed as an active skill, and none of its
structural templates were applied. See "What was ruled out" below.

Seven dimensions, 10 points each, pass at >=56/70; any dimension under 7 is
flagged for revision by the rubric's own script.

| # | Dimension | Before | After | Note |
|---|---|---:|---:|---|
| 1 | Overall argument quality | 9 | 9 | Thesis clear; §4.4 and §6.2 pre-empt the two obvious referee objections |
| 2 | Literature integration | **5** | 9 | Was 11 works cited in prose with no bibliography; 17 entries now, all checked against sources |
| 3 | Clarity & accessibility | 9 | 9 | — |
| 4 | Originality & contribution | 9 | 9 | Fee-schedule sourcing from 16 dated captures is the novel input |
| 5 | Methodological rigor | 9 | 9 | Pre-specification dated; post-hoc labelled; own gaps named |
| 6 | Structure & organization | 8 | 9 | One broken cross-reference |
| 7 | Platform & style conformity | **5** | 9 | Author block, references, trimmed abstract, elsarticle build, both required declarations |
|  | **Total** | **54/70** | **63/70** | Gate is 56 |

## What was fixed

1. **Broken cross-reference.** §8 pointed at "the event study in §6.2"; §6.2 is
   the identifying-assumption discussion and the event study is §6.3.
2. **"Among the most replicated findings" was uncited**, in the opening sentence
   of the introduction and again in §8. Now carries Thaler and Ziemba (1988),
   Ottaviani and Sørensen (2008), Snowberg and Wolfers (2010), with Wolfers and
   Zitzewitz (2004) for prediction markets as forecasting instruments.
3. **The Polymarket reversed-sign claim in §7 was uncited.** Now carries Qin and
   Yang (2026), which `docs/analysis_plan.md` had recorded but the draft had not.
4. **McLean and Pontiff (2016) was absent from the whole repository**, although
   `CLAUDE.md` §5 specifies that framing and §6.7 tests exactly their question.
   Added to §8 as its own paragraph.
5. **No reference list existed.** Added, 17 entries, each checked against its
   source on 2026-08-27. Becker (2026) is *The Microstructure of Wealth Transfer
   in Prediction Markets*, SSRN 7217640; Whelan (2023) is *How Do Prediction
   Market Fees Affect Prices and Participants?*, CEPR DP 17972 / MPRA 116926;
   Qin and Yang (2026) is *Polymarket-v1 Database*, arXiv:2606.04217.
6. **The abstract was 376 words.** Trimmed to 238, with the pre-specified null
   still leading and the exploratory label still attached. The original is kept
   as Appendix A for the preprint posting, where no length cap applies.

## Declarations, added 2026-08-28

Two, and the second was missing entirely rather than merely unconfirmed.

**Declaration of interest --- settled.** The author confirmed no competing
interest and no trading on Kalshi, so the `AWAITING AUTHOR CONFIRMATION`
placeholder is replaced by a statement in both papers.

**Declaration of Generative AI --- was absent, now added.** Elsevier requires it
as a separate named section placed immediately before the reference list; the
rubric does not ask for it and neither did this scorecard, which is why the gap
survived a review that was otherwise looking at exactly this dimension. It names
the tool, what it was used for --- drafting and revising prose, and generating
the collection and analysis code --- and the author's full responsibility for
the content.

The two are deliberately kept apart from the methodology. AI appears here only
as a writing and coding tool; nothing in this paper's analysis treats AI as an
object of study, and the declaration must not read as though it did.

Both are now enforced: `tools/lint_tex.py` fails if either section is missing,
if the AI declaration follows the bibliography instead of preceding it, or if an
`AWAITING` placeholder survives; `tools/verify_paper_figures.py` applies the
same three checks to both Markdown manuscripts.

## What is still open

- **The LaTeX build compiles, as of 2026-08-28.** `paper_a_composition.tex`
  builds to a 20-page PDF with no errors and no undefined references, and
  `tools/build_paper_pdf.py` then checks the rendered PDF against the analysis
  artifacts (22/22). Two defects surfaced only at compile time and neither was
  visible to the structural linter: `microtype`'s font expansion is a fatal
  error on bitmap fonts, and stock Computer Modern under T1 had MiKTeX
  generating and embedding a METAFONT bitmap for the title — a fuzzy heading in
  a submitted paper. `lmodern` fixes both; every glyph in the PDF is now Type1.
- **IJF's exact abstract cap is unverified.** An earlier version of this file
  asserted ~200 words. ScienceDirect returns 403 to automated fetches, so the
  number could not be confirmed and the assertion is withdrawn; 238 words is
  safely inside the range Elsevier economics titles normally set, but the cap
  should be read off the Guide for Authors by hand before submission.

**No standing check re-verifies the paper's numbers against the artifacts.** The
20/20 and 12/12 verification passes were run once, by hand. Every figure in the
paper is regenerable from `reports/r1/r1_report.json`,
`reports/r2/verdict_lock.json`, `reports/r2/escalation_run.json` and
`reports/r2/event_study.json`, so a script could assert them on every commit.
Recommended, not done here.

## What the citation check turned up

Two findings beyond the references themselves, both from reading the sources
rather than the notes:

**The source paper is still a working paper.** Karl Whelan's own research page
lists *Makers and Takers* (January 2026, with Bürgi and Deng) under "Working
Papers" with no journal status. `CLAUDE.md` §5 requires this be checked
immediately before submission, and it was checked on 2026-08-27: **Paper B stays
held**, since its target outlet requires the original to be published.

**GWU Working Paper 2026-001 carries a variant title.** Its cover sheet, dated
February 2026, reads "Makers *or* Takers". This is a cover-sheet variant and
nothing more: the paper's own title page inside that document reads "Makers
*and* Takers ... January 2026", and its 44 content pages are identical to the
January version page for page. All ten pinned replication targets — 12,403
events, 46,282 contracts, 156,986 prices, 106,209 tail counts, −9.64%, −31.46%,
ψ = 0.034, α = −1.736, +2.6%, 63 dropped — appear unchanged in both. The
replication targets are stable and the citation is correct as written; a
footnote in §8 now records the variant so nobody chasing that number concludes
they have found a different paper.

## Source audit against the original PDF, 2026-08-28

The replicated paper was re-read in full and every claim both drafts attribute
to it was checked against the text. The copy supplied matched the January 2026
version already fetched from karlwhelan.com character for character, so the
drafts had been built against the right document.

**All 25 numeric and factual attributions hold.** Counts, returns, maker shares,
the Mincer-Zarnowitz coefficients, all five by-year slopes, the filters and the
fee formula are exactly as the drafts state them.

**Three passages were presented as quotations that the original does not say.**
They were paraphrases from this project's spec notes that hardened into
quotation marks somewhere between the spec and the draft:

| Draft said | The original says |
|---|---|
| "total traded volume at closure >= $1,000" | "We focus only on contracts that have reached a total trading volume upon market closure of at least $1,000" |
| "Last trade before the same time on each of up to 10 prior days" | "the final traded price as the market closed and also, **where available**, previous prices from 24-hour intervals up to 10 days before markets closed" |
| "some evidence the bias is diminishing" | "there is some evidence that the bias in prices is diminishing over time" |

Two of the three sat in sections whose entire argument is about what the
original's prose says, which is the worst place to paraphrase inside quotation
marks, because there the exact words are the evidence. Correcting the second one
strengthened the argument rather than weakening it: "where available" is a
plainer statement of the skip reading than our paraphrase was, and the original
describes the same construction a second time without mentioning gaps at all.
Paper B now quotes both descriptions and observes that neither settles what
their own counts settle.

**And the original supplies an objection that neither draft answered.** BDW
write: "Our results below are not sensitive to cutting the data off in December
2024 or to excluding the category containing sports bets." Paper A's headline
result is that sports composition contaminates the aggregate at that boundary,
so this is the first thing a referee -- or these authors -- would raise, and it
appeared nowhere in the paper. `CLAUDE.md` Section 1 had anticipated it
explicitly and told the drafts not to cite their robustness as covering ours;
the instruction was there and the paragraph was missing.

Paper A Section 4.4 now answers it, and the answer is arithmetic: sports is
**4.3% of the observations inside their window** against **58.8% after the
boundary**, a factor of fourteen. Deleting a category worth one observation in
twenty-three barely moves an estimate, which is what they found; the problem
arises from the share becoming a majority after their sample ends, so no test
run inside their window could have detected it.

**What this says about the rubric.** The rubric scored argument quality 9/10 and
did not find this, because it reviews a paper against itself -- its internal
logic, its structure, its coverage of its own claims. It cannot know that the
work being replicated pre-empts the headline result, because it never reads that
work. A checklist is not a referee, and the gap between them is exactly this
kind of finding.

`tools/audit_source_quotes.py` now checks that every quoted fragment in both
drafts is a recorded quotation, with the recorded set in
`docs/source_quotes.yaml` and an optional `--pdf` mode that re-verifies them
against the source. The paper itself is not committed: it is someone else's
work and this repository is public.

## What was ruled out

**The toolkit's section templates and venue guidance were not applied.** Its
section guides cover Abstract, Introduction, Conceptual/Theoretical chapter,
Argument chapter, Critical Review and Case Study; there is no Data,
Identification, Results or Robustness section anywhere in it, and
`writing_standards.md` and `composer/SKILL.md` contain zero occurrences of
"empirical", "regression", "statistic", "econometric" or "robustness". Its
platform guidance targets PhilArchive, PhilSci-Archive and philosophy arXiv.
Reshaping an econometrics paper to that skeleton would be a downgrade.

**The strategist skill was not run at all.** Its Phase 1 (sample 8–10 papers to
infer a venue) and Phase 2 (20–50-source gap analysis) duplicate decisions this
project already made on harder evidence — the JCRE finding and the two-paper
split recorded in `docs/analysis_plan.md` Addendum 5.

**The rubric's literature thresholds were applied with judgement, not
mechanically.** It scores under 20 sources as "needs revision", a philosophy
norm; 15–20 references is normal for an IJF empirical note. Dimension 2 is
scored 7 rather than the 3–4 the rubric's own bands would give, because the
defect was the *missing bibliography and the uncited headline claims*, not the
count.
