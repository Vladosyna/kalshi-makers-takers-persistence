# SSRN submission sheet — Paper A

**2027-01-01, for the revised version.** Everything SSRN's form asks for, in the
order it asks. The paper itself is `paper_a_composition.md`; this file is not part
of it. The first version was posted as SSRN 7364100 on 29 August 2026 under the
title "Composition Shift and the Measurement of Bias in a Growing Prediction
Market". Its main result is withdrawn, and the new PDF says so on its first page.
The sheet for that version is in the git history (c15e020). The revised version was
posted under the same number on 1 January 2027.

**The text here is ahead of SSRN by one citation.** After posting, Kampakis, Sun and Firoozye (2026, arXiv:2612.15568)
was added to Section 2 and to the references, for the journal. Nothing else changed, and nothing was uploaded to SSRN
for it. The sentence was compared with Sections 2.4 and 3.2 of the preprint (version 1). Their calibration error falls
from 1.11 to 0.39 points toward the listed close. On the three clocks tied to events in the price path it goes from 2.40
to 2.87, from 2.45 to 2.82 and from 3.02 to 5.20. No clock counts from the opening. These numbers hold for a fixed
set of markets, observed at every horizon, and the sentence says so: in their Figure 4, over all markets, the error
falls on the winner-crossing clock too.

**The text is final since 2 January 2027**, apart from what the author finds when reading it through.

## Title

Which Price, Which Mix? Measuring the Favorite–Longshot Bias in a Growing
Prediction Market: Evidence from Kalshi, 2021–2026

## Author

Vladyslav Yurchyna — Independent Researcher — vlad.yurchina@outlook.com

## Abstract (plain text, 149 words, same as the manuscript)

Tests for bias in prediction markets need a price for each contract and a pool of contracts. On a fast-growing venue those choices can decide the result. We estimate the favorite–longshot slope on 424,646 Kalshi contracts under seven rules for reading the price. For contracts closed before May 2025 it is +0.025 on the usual sample and −0.028 a day after opening, both distinguishable from zero. Final trades give a positive slope mechanically: most come once the outcome is clear, but prices rarely pass 1 or 99 cents. Early trades give a negative one, partly from bid–ask bounce. Sports went from 4% to 57% of prices, and the contribution of composition is not identified. Read literally, the same data say that the bias persisted, strengthened, appeared or was never there. The effect of Kalshi's 2025 maker fee is too imprecise to sign. Studies should state price, moment and mix.

## Keywords

prediction markets; favorite–longshot bias; forecast evaluation; calibration;
microstructure noise; composition effects

## SSRN classifications

> **Kept as a record of August 2026.** SSRN does not change classifications after
> posting, so these stay with the revised version. The reasons in the table describe
> the first version. Entry 4 was chosen for the difference-in-differences and the
> event study, which are now one application and not the paper's contribution.

Read off SSRN's live taxonomy on 2026-08-28 (the FEN and ERN eJournal offering
pages), not reconstructed from memory. Two constraints from SSRN's own
documentation shape the choice:

- **At least one, at most seven.**
- **They cannot be changed after posting** — SSRN will not add or remove
  classifications on an existing submission. So this is a one-shot decision, and
  the cost of a marginal pick is only dilution, never a lost chance to fix it.

Seven, ranked by fit. The first two are where the paper actually lives; the rest
buy reach into audiences that would not otherwise see it.

| # | Network | Classification |
|---|---|---|
| 1 | FEN | **Capital Markets: Market Efficiency** — the favorite–longshot bias is a market-efficiency finding, and the persistence question is the efficiency question |
| 2 | FEN | **Capital Markets: Market Microstructure** — maker/taker structure, the per-series fee schedule, the exploitable margin |
| 3 | ERN | **Econometric Modeling: Capital Markets – Forecasting** → topic *ERN: Forecasting Techniques* — contract prices as forecasts and their calibration; also the closest audience to the target journal |
| 4 | ERN | **Econometrics: Multiple Equation Models** → topic *ERN: Cross-Sectional Models, Spatial Models, Treatment Effect Models (Multiple)* — the staggered difference-in-differences and the event study, which is the paper's methodological contribution |
| 5 | FEN | **Behavioral & Experimental Finance** — the favorite–longshot literature this paper takes as established |
| 6 | ERN | **Econometrics: Data Collection & Data Estimation Methodology** → topic *ERN: Collecting, Estimating, & Organizing Microeconomic Data* — a 376.8M-fill tape rebuilt from a public API and a fee schedule reconstructed from sixteen dated primary captures |
| 7 | FEN | **Derivatives** — Kalshi event contracts are CFTC-regulated binary derivatives, consistent with the paper's own G13 |

**Deliberately not chosen.** *Cryptocurrency Research* (the paper is not about
crypto, and the hourly-reset crypto series are excluded by the duration filter);
*ERN: Behavioral Economics (Topic)*, which duplicates entry 5 on the economics
side; *Econometric Modeling: Financial Markets Regulation*, since the fee
schedule is an input here rather than the object of study; and
*Econometrics: Panel Data Models*, which entry 4 already covers and which would
spend a slot describing the estimator's data shape rather than its identifying
strategy.

## JEL classification (separate from the above)

C52 (Model Evaluation, Validation, and Selection)
C53 (Forecasting and Prediction Methods; Simulation Methods)
G13 (Contingent Pricing; Futures Pricing)
G14 (Information and Market Efficiency; Event Studies)

D47 (Market Design) was listed for the first version and is dropped.

## Licence

**CC BY-NC-ND.**

Elsevier's preprint policy permits sharing "anywhere at any time" and imposes no
licence requirement on preprints -- its CC BY-NC-ND requirement applies to the
*accepted manuscript* after peer review. There is no funder mandate here, so
nothing forces CC BY.

CC BY-NC-ND is chosen because it is the licence Elsevier itself asks for on the
accepted manuscript, so the preprint and the eventual journal version do not
conflict on terms; because ND protects statements that must not be separated
from their conditions (each slope in this paper holds for one clock, one kind of
price and one mix); and because NC keeps commercial
reuse under the author's control in a paper that documents an exploitable
trading margin.

Rejected: **CC BY**, which permits commercial derivatives with no funder
requiring it, and which publishers sometimes object to on preprints;
**CC0**, which waives attribution entirely and works against the author in a
project with a stated concern about being scooped; and **all rights reserved**,
which is safest but makes the preprint non-redistributable, losing reach for no
gain.

CC licences are irrevocable, but non-exclusive: copyright stays with the author,
who remains free to grant a publisher whatever rights the published version
needs. The preprint stays CC BY-NC-ND; the journal version gets its own terms.

**The repository follows since 2 January 2027.** Its MIT license had covered the papers as well. They now have
[their own](LICENSE.md), CC BY-NC-ND 4.0, and MIT stays for the code and the result files. What was published before
that day stays available under MIT, since a license once given cannot be taken back. The root `LICENSE` is unchanged:
GitHub reads it, and it goes into the archive for the reviewers, whose README makes the same exception for the manuscript.

**The journal's policy on preprints: a posted version is no obstacle.** The guide for authors, read in full on 2027-01-01, says
that appearing in a working paper series does not disqualify a paper.

## The journal: International Journal of Forecasting

**To be submitted by 8 January 2027.**

**The prices are not supplied until Kalshi agrees.** Kalshi's [Developer Agreement](https://kalshi.com/developer-agreement) v1.1,
section 3.1, allows nobody to share data from its interface without written permission (read on 2027-01-01). The author asked for it in a
letter to research@kalshi.com on 2027-01-01. The letter that was sent is not the earlier draft `dist/letter_to_kalshi.md`. No answer has come yet.

- The archive for the reviewers is built without the ten files of prices. They get the code, the results and the commands that collect
  the prices. `paper_a_checks.py` and the tests run without prices, `reproduce_paper_a.py` does not.
- The journal version says so, in a sentence that `paper_tex.anonymous()` puts in. The preprint never said that prices are supplied and is unchanged.
- If Kalshi agrees: change that sentence, build the PDF, then run `build_review_archive.py --with-prices`. It writes
  `dist/review_archive_with_prices.zip`, and says when the sentence has not been changed yet. Permission to show the prices to
  reviewers is not yet permission to publish them: the journal posts the data of accepted papers.
- Ruled out: sending the prices with a request to keep them private. The agreement speaks of any third party, and reviewers are one.

From the [guide for authors](https://www.sciencedirect.com/journal/international-journal-of-forecasting/publish/guide-for-authors),
read in full in a browser on 2027-01-01:

- **Review is double-anonymised.** The journal gets `paper_a_composition_journal.pdf`, which has no author, e-mail,
  repository address, note on the replaced version or SSRN number. It speaks of "an earlier draft" and not of a first version.
  The cover letter to the editor has to say that a version was posted on SSRN, that its main result is withdrawn, and why.
- **The abstract has 100 to 150 words.** It has 149. The tests fail if it leaves that range.
- **Data are expected with the submission**, or instructions for getting them. Code is encouraged, not required. After acceptance
  the data are posted on the journal's website, so the prices read off Kalshi's interface would become public. Until Kalshi agrees we
  give the instructions, see above.
- **No size limit is given for supplementary files.** For video the guide prefers at most 150 MB a file. The archive has 5 MB, with prices 59 MB.

Done on 2027-01-01, from the same guide:

- **The journal version is double-spaced**, the preprint is not. The `review` option of elsarticle was tried first and left out:
  it sets one and a half lines.
- **References read "Name, A. & Name, B. (Year). Title. Journal, volume(issue), pages".** Preprints have a DOI, web pages the day
  they were read. Authors, year, volume, issue and pages were compared with Crossref, and with RePEc for Mincer and Zarnowitz (1969),
  which Crossref does not have. For Blinder and Oaxaca it gives only the first page. Nothing had to be corrected.
  Citations in the text stay as they were.
- **The heading of the AI declaration** is the journal's, "... in the manuscript preparation process". The text under it is unchanged.
- **The journal version has its own keywords:** probability forecasting, evaluating forecasts, calibration, decomposition, financial
  markets, market microstructure. The journal asks that keywords do not repeat the title, and ours repeated "prediction markets" and
  "favorite–longshot bias". Five of the six are on [its list](https://forecasters.org/ijf/keywords/), read on 2027-01-01; "market
  microstructure" is not, and the list is a recommendation. `paper_tex.anonymous()` puts them in. The Markdown, the preprint and the
  section Keywords above keep the old ones, because they already stand on SSRN. The JEL codes are the same in both.

Kept outside this repository, because they hold personal details: the title page with the postal address, the list of 4 to 6 possible
referees, and the answers for Elsevier's form on competing interests, which is uploaded as a .docx. The roles in the CRediT terms are
on the title page.

From [the editor's page](https://pierrepinson.com/ijf.html), read on 2027-01-01:

- **Code and data come with an empirical paper**, to be published as an online supplement. The page does not say at what
  stage, does not mention anonymity of the supplement or a size limit, and says nothing on preprints.
- The repository carries the author's name, so reviewers get `review_archive.zip` instead. `python tools/build_review_archive.py`
  builds it into `dist/`, which is not in git, without the prices. What it holds and what was taken out is in its own README.
  The journal version says that such a copy is supplied, so it has to be attached. Build it again after any change to the manuscript.
- Figures are wanted as PDF or EPS. Both exist as PDF in `reports/final/figures/`.

## Funder statement

> This research did not receive any specific grant from funding agencies in the
> public, commercial, or not-for-profit sectors.

The standard Elsevier phrasing for unfunded work, used verbatim so that SSRN's
field and the eventual journal submission do not diverge. It must also stay
consistent with the manuscript's own Declaration of interest, which already
states that no funding was received.

## Files to upload

- `paper_a_composition.pdf`, the preprint, as a revision of SSRN 7364100.
- Not `paper_a_composition_journal.pdf`: that one is anonymous, for the journal.
- Not `dist/review_archive.zip`: that one is for the journal's reviewers.
- No data files. The repository link below carries the pipeline and artifacts.

## Repository / data availability statement

The collection pipeline, analysis code, sixteen archived captures of Kalshi's
fee schedule with the parser producing a machine-readable step function, the
category mapping table, and the committed analysis plan with dated amendments
are public and MIT-licensed at
`github.com/Vladosyna/kalshi-makers-takers-persistence`. The repository contains
no execution code: every endpoint used is public and unauthenticated.

## Declarations carried in the manuscript

Two, both already written into the paper:

- **Declaration of interest** --- none. The author does not trade on Kalshi,
  holds no positions on the venue studied, has no relationship with the exchange
  or with the replicated authors, and received no funding.
- **Declaration of generative AI and AI-assisted technologies in the manuscript
  preparation process** --- Claude (Anthropic), used to draft and revise prose and to
  generate the collection and analysis code, with the author taking full
  responsibility. Elsevier requires this as its own section immediately before
  the reference list, which is where it sits. SSRN does not require it, but the
  posted preprint and the journal submission should not differ on a disclosure.

## One thing to settle before uploading

**The companion replication is not posted with this.** Paper B is held until the
original is published. If both went up together, a reader would take the
replication as also submitted somewhere, which is not the case.
