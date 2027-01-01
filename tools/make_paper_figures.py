"""Draw the two figures of paper A from the committed result files.

    python tools/make_paper_figures.py            # run from the repository root
    python tools/make_paper_figures.py OUTDIR

Every number is read from reports/r2/*.json; nothing is typed in. Writes
figure1.pdf/.png (the slope by clock and price) and figure2.pdf/.png (the event
study) to reports/final/figures unless OUTDIR is given.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

R2 = Path("reports/r2")
PRE, POST = "#2a78d6", "#eb6834"
INK, SOFT, GRID, AXIS = "#191919", "#555555", "#e7e7e7", "#9a9a9a"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 10, "axes.edgecolor": AXIS, "axes.linewidth": 0.7, "text.color": INK,
    "xtick.color": SOFT, "ytick.color": INK, "pdf.fonttype": 42,
})


def load(name: str) -> dict:
    return json.loads((R2 / name).read_text(encoding="utf-8"))


def triple(e: dict) -> tuple[float, float, float]:
    return e["point"], e["ci_lo"], e["ci_hi"]


def figure1(out: Path) -> None:
    v2, second, third = load("decomposition_v2.json"), load("second_pass.json"), load("third_pass.json")
    main = [
        ("Standard sample: final trade\nand up to 10 prior days", v2["specs"]["primary"]["estimates"]),
        ("Prior days 1–10 only", v2["specs"]["e4a_no_lookback_day_0"]["estimates"]),
        ("24 hours before close", v2["specs"]["e4b_24h_before_close"]["estimates"]),
        ("24 hours before scheduled end,\ncontracts still open", third["scheduled"]["s1"]["estimates"]),
        ("24 hours before scheduled end,\nall contracts", third["scheduled"]["s2"]["estimates"]),
        ("72 hours after open", second["b1"]["open_72h"]["decomposition"]["estimates"]),
        ("24 hours after open", second["b1"]["open_24h"]["decomposition"]["estimates"]),
    ]
    quotes = third["quotes"]["both_sides"]
    sample = [
        ("Last trade", {"psi_pre": quotes["last"]["pre"], "psi_post": quotes["last"]["post"]}),
        ("Bid–ask midpoint", {"psi_pre": quotes["midpoint"]["pre"], "psi_post": quotes["midpoint"]["post"]}),
    ]
    fig, (a, b) = plt.subplots(
        2, 1, figsize=(6.3, 5.6), sharex=True, gridspec_kw={"height_ratios": [7, 2.1], "hspace": 0.24})
    for ax, rows, title in ((a, main, "A. Last trades, all contracts, seven clocks"),
                            (b, sample, "B. Quote sample, 24 hours after open: same contracts, two prices")):
        for i, (_, e) in enumerate(rows):
            for key, dy, color, marker in (("psi_pre", -0.16, PRE, "o"), ("psi_post", 0.16, POST, "s")):
                p, lo, hi = triple(e[key])
                ax.plot([lo, hi], [i + dy] * 2, color=color, lw=1.6, solid_capstyle="butt", zorder=2)
                ax.plot(p, i + dy, marker, color=color, ms=6, mec="white", mew=0.8, zorder=3)
        ax.set_yticks(range(len(rows)), [r[0] for r in rows])
        ax.set_ylim(len(rows) - 0.5, -0.5)
        ax.axvline(0, color=INK, lw=0.8, zorder=1)
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.set_title(title, loc="left", fontsize=10, pad=6)
    b.set_xlim(-0.1, 0.064)
    b.set_xlabel(r"Slope $\psi$ of $(Y-P)$ on $P$: right of zero is favorite–longshot bias", color=SOFT)
    a.plot([], [], "o-", color=PRE, ms=6, mec="white", lw=1.6, label="Closed before May 2025")
    a.plot([], [], "s-", color=POST, ms=6, mec="white", lw=1.6, label="Closed May 2025 – June 2026")
    a.legend(loc="lower center", bbox_to_anchor=(0.36, 1.07), ncol=2, frameon=False, fontsize=9.5)
    save(fig, out / "figure1")


def figure2(out: Path) -> None:
    event, contrast = load("second_pass.json")["event_repaired"], load("third_pass.json")["event_contrast"]
    ks = sorted(int(k) for k in event["coefficients"])
    fig, ax = plt.subplots(figsize=(6.3, 3.3))
    ax.axhline(0, color=INK, lw=0.8, zorder=1)
    ax.axvline(-0.5, color=AXIS, lw=0.8, ls=(0, (4, 3)), zorder=1)
    for k in ks:
        color, marker = (PRE, "o") if k < 0 else (POST, "s")
        c = event["coefficients"][str(k)]
        ax.plot([k, k], [event["ci_lo"][str(k)], event["ci_hi"][str(k)]], color=color, lw=1.6, zorder=2)
        ax.plot(k, c, marker, color=color, ms=6, mec="white", mew=0.8, zorder=3)
    ax.plot(-1, 0, "o", mfc="white", mec=PRE, mew=1.3, ms=6, zorder=3)
    ax.annotate("reference", (-1, 0), (-1, 0.018), ha="center", fontsize=8.5, color=SOFT)
    for lo, hi, m, color in ((-6.35, -0.65, contrast["mean_pre"], PRE), (-0.35, 9.35, contrast["mean_post"], POST)):
        ax.plot([lo, hi], [m, m], color=color, lw=1.1, ls=(0, (1.5, 1.8)), zorder=1.5)
    means = " and ".join(f"{contrast[k]:.3f}".replace("-", "−") for k in ("mean_pre", "mean_post"))
    ax.annotate(f"dotted: period means, {means}", (9.4, 0.118), ha="right", fontsize=8.5, color=SOFT)
    ax.set_xticks(range(-6, 10), ["≤−6"] + [str(k).replace("-", "−") for k in range(-5, 9)] + ["≥9"])
    ax.set_xlabel("Months from the first maker fee on the series", color=SOFT)
    ax.set_ylabel(r"$\delta_k$, slope relative to month −1", color=SOFT)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.tick_params(axis="y", colors=SOFT)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, out / "figure2")


def save(fig, stem: Path) -> None:
    # Without the date: it carries the time zone, and a paper under anonymous review must not say where it was made.
    fig.savefig(stem.with_suffix(".pdf"), bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(stem.with_suffix(".png"), bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("reports/final/figures")
    target.mkdir(parents=True, exist_ok=True)
    figure1(target)
    figure2(target)
    print(f"figure1 and figure2 -> {target}")
