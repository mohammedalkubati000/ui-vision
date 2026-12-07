"""Builds the two figures used in the final report (does not modify results/).

Run from the project root:   python report/make_report_figures.py
Reads results/predictions.csv; writes report/figures/fig_architecture.png and fig_confusion.png.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)
INK, INK2 = "#191919", "#666666"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK})


def box(ax, x, y, w, h, text, fc, ec, fs=6.6, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal", linespacing=1.25)


def arrow(ax, x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=8,
                                 lw=1.0, color=INK2, shrinkA=0, shrinkB=0))


def architecture():
    fig, ax = plt.subplots(figsize=(7.1, 2.2), dpi=250)
    ax.set_xlim(-0.012, 1.012); ax.set_ylim(0, 1); ax.axis("off")
    fs = 5.9
    box(ax, 0.0, 0.28, 0.185, 0.46, "Data generation\n6 HTML components\n5 CSS variables\nChromium (Playwright)\n600 pairs", "#f2f2f2", "#999999", fs)
    box(ax, 0.225, 0.28, 0.165, 0.46, "Split by component\ntrain 300\nval 100 (alert)\ntest 100 (form)\nhold-out 100 (profile)", "#f2f2f2", "#999999", fs)
    box(ax, 0.435, 0.58, 0.285, 0.36, "SSIM baseline\ngrayscale; match if SSIM >= 0.921\n(threshold from train + val)", "#fde6da", ORANGE, fs)
    box(ax, 0.435, 0.04, 0.285, 0.46, "Siamese ResNet18\n(ImageNet initialisation)\nshared backbone -> fa, fb\n[|fa - fb|, fa * fb] -> MLP\nmatch if p(match) >= 0.5", "#d9e9fb", BLUE, fs)
    box(ax, 0.765, 0.28, 0.115, 0.46, "Verdict\nHigh Match /\nVisual\nMismatch", "#f2f2f2", "#999999", fs)
    box(ax, 0.915, 0.28, 0.085, 0.46, "FastAPI\n/compare\n+ Next.js\ndashboard", "#f2f2f2", "#999999", fs)
    arrow(ax, 0.187, 0.51, 0.223, 0.51)
    arrow(ax, 0.392, 0.58, 0.433, 0.72); arrow(ax, 0.392, 0.44, 0.433, 0.27)
    arrow(ax, 0.722, 0.76, 0.763, 0.60); arrow(ax, 0.722, 0.27, 0.763, 0.42)
    arrow(ax, 0.882, 0.51, 0.913, 0.51)
    fig.savefig(OUT / "fig_architecture.png", bbox_inches="tight", pad_inches=0.02, facecolor="white")
    plt.close(fig)


def confusion():
    rows = list(csv.DictReader(open(ROOT / "results" / "predictions.csv", encoding="utf-8")))
    cmap = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#1b64be", "#0e3d7e"])
    names = {"val": "Validation (alert)", "test": "Test (form)", "holdout": "Hold-out (profile)"}
    fig, axes = plt.subplots(2, 3, figsize=(7.1, 3.35), dpi=250, facecolor="white")
    for i, (model, col) in enumerate([("SSIM baseline", "ssim_pred"), ("CNN (final)", "cnn_pred")]):
        for j, split in enumerate(["val", "test", "holdout"]):
            ax = axes[i][j]
            sub = [r for r in rows if r["split"] == split]
            tn = sum(r["label"] == "match" and r[col] == "match" for r in sub)
            fp = sum(r["label"] == "match" and r[col] == "mismatch" for r in sub)
            fn = sum(r["label"] == "mismatch" and r[col] == "match" for r in sub)
            tp = sum(r["label"] == "mismatch" and r[col] == "mismatch" for r in sub)
            assert tn + fp + fn + tp == 100
            m = [[tn, fp], [fn, tp]]
            ax.imshow(m, cmap=cmap, vmin=0, vmax=60)
            for a in range(2):
                for b in range(2):
                    ax.text(b, a, m[a][b], ha="center", va="center", fontsize=11, fontweight="bold",
                            color="white" if m[a][b] > 30 else INK)
            ax.set_xticks([0, 1], ["match", "mismatch"], fontsize=6.5)
            ax.set_yticks([0, 1], ["match", "mismatch"], fontsize=6.5, rotation=90, va="center")
            ax.set_title(f"{model} - {names[split]}", fontsize=7, color=INK, pad=3)
            if j == 0: ax.set_ylabel("true label", fontsize=6.5, color=INK2)
            if i == 1: ax.set_xlabel("predicted", fontsize=6.5, color=INK2)
            for sp in ax.spines.values(): sp.set_visible(False)
            ax.tick_params(length=0)
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT / "fig_confusion.png", bbox_inches="tight", pad_inches=0.02, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    architecture(); confusion(); print("wrote", sorted(p.name for p in OUT.iterdir()))
