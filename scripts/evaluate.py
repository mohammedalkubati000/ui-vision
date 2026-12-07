"""Stage 3 - evaluation: SSIM baseline vs CNN (final) vs Hybrid on val / test / holdout.

Run from the project root:   python scripts/evaluate.py
Nothing here is trained or tuned. The SSIM threshold (0.921) is re-derived from
train+val only (same rule as baseline_eval.py) and must match; the CNN uses the
saved weights models/best.pt with the fixed decision rule p(match) >= 0.5.

Class definition (stated explicitly because older scripts used the opposite one):
    POSITIVE class = "mismatch"  (a visual defect the tool is supposed to flag)
    TP = real mismatch flagged as mismatch      FN = real mismatch called match (MISSED BUG)
    FP = real match flagged as mismatch (FALSE ALARM)      TN = real match called match
Per-class numbers for "match" are reported as well, plus macro-F1.

Outputs (results/):
    predictions.csv          one row per evaluated pair and the three models' verdicts
    metrics.csv / .json      accuracy, precision, recall, F1, confusion counts per split x model
    confusion_matrices.png   SSIM vs CNN, per split
    comparison.png           accuracy and mismatch-F1, per split x model
"""
import csv
import hashlib
import json
import shutil
import time
from pathlib import Path

import matplotlib
import torch

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from predict import ROOT, SSIM_T, SiameseNet, load, prep  # noqa: E402

SAMPLES = ROOT / "dataset" / "samples"
OUT = ROOT / "results"
CLASSES = ["match", "mismatch"]

# component -> split (same mapping as train_cnn.py / baseline_eval.py)
COMP_SPLIT = {"card": "train", "button": "train", "navbar": "train",
              "alert": "val", "form": "test", "profile": "holdout"}
EVAL_SPLITS = ["val", "test", "holdout"]
MODELS = ["SSIM", "CNN", "Hybrid"]


def backup_then_write_path(path: Path) -> Path:
    """Never silently overwrite an earlier result: keep a timestamped copy."""
    if path.exists():
        bdir = OUT / "_backup"
        bdir.mkdir(exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S", time.localtime(path.stat().st_mtime))
        shutil.copy2(path, bdir / f"{path.stem}.{stamp}{path.suffix}")
    return path


def counts(y_true, y_pred):
    """Confusion counts with positive = mismatch. Inputs are lists of 'match'/'mismatch'."""
    tp = sum(t == "mismatch" and p == "mismatch" for t, p in zip(y_true, y_pred))
    fn = sum(t == "mismatch" and p == "match" for t, p in zip(y_true, y_pred))
    fp = sum(t == "match" and p == "mismatch" for t, p in zip(y_true, y_pred))
    tn = sum(t == "match" and p == "match" for t, p in zip(y_true, y_pred))
    return tp, fn, fp, tn


def div(a, b):
    return a / b if b else None   # None = undefined (reported as blank, never as 0)


def prf(tp, fp, fn):
    p, r = div(tp, tp + fp), div(tp, tp + fn)
    f = div(2 * p * r, p + r) if (p is not None and r is not None) else None
    return p, r, f


def metrics_row(split, model, y_true, y_pred):
    tp, fn, fp, tn = counts(y_true, y_pred)
    n = tp + fn + fp + tn
    assert n == len(y_true)
    p_mm, r_mm, f_mm = prf(tp, fp, fn)          # positive = mismatch
    p_ma, r_ma, f_ma = prf(tn, fn, fp)          # positive = match (for completeness)
    macro = (f_mm + f_ma) / 2 if (f_mm is not None and f_ma is not None) else None
    return {
        "split": split, "model": model, "n": n,
        "accuracy": (tp + tn) / n,
        "precision_mismatch": p_mm, "recall_mismatch": r_mm, "f1_mismatch": f_mm,
        "precision_match": p_ma, "recall_match": r_ma, "f1_match": f_ma,
        "macro_f1": macro,
        "TP_mismatch_found": tp, "FN_missed_bug": fn, "FP_false_alarm": fp, "TN_match_ok": tn,
    }


def main():
    OUT.mkdir(exist_ok=True)

    # ---- inputs -------------------------------------------------------------------
    with open(ROOT / "dataset" / "labels.csv", encoding="utf-8") as f:
        labels = list(csv.DictReader(f))
    with open(ROOT / "dataset" / "baseline_results.csv", encoding="utf-8") as f:
        ssim = {r["id"]: float(r["ssim"]) for r in csv.DictReader(f)}
    assert set(ssim) == {r["id"] for r in labels}, "baseline_results.csv and labels.csv disagree"

    # ---- SSIM threshold must come from train+val only (never from test/holdout) ---
    fit = [(ssim[r["id"]], r["label"]) for r in labels if COMP_SPLIT[r["component"]] in ("train", "val")]

    def fit_acc(t):
        return sum((s >= t) == (lab == "match") for s, lab in fit) / len(fit)

    t_fit = max((t / 1000 for t in range(500, 1000)), key=fit_acc)
    assert abs(t_fit - SSIM_T) < 1e-9, f"SSIM_T={SSIM_T} but train+val optimum is {t_fit}"

    # ---- CNN ------------------------------------------------------------------------
    ckpt = ROOT / "models" / "best.pt"
    ckpt_md5 = hashlib.md5(ckpt.read_bytes()).hexdigest()
    model = SiameseNet()
    model.load_state_dict(torch.load(ckpt, map_location="cpu"))
    model.eval()

    pred_rows = []
    for split in EVAL_SPLITS:
        rows = [r for r in labels if COMP_SPLIT[r["component"]] == split]
        A = torch.stack([load(SAMPLES / f"{r['id']}_design.png") for r in rows])
        B = torch.stack([load(SAMPLES / f"{r['id']}_code.png") for r in rows])
        with torch.no_grad():
            p_match = torch.cat([torch.softmax(model(prep(A[i:i + 32]), prep(B[i:i + 32])), 1)[:, 1]
                                 for i in range(0, len(rows), 32)]).tolist()
        for r, p in zip(rows, p_match):
            s_pred = "match" if ssim[r["id"]] >= SSIM_T else "mismatch"
            c_pred = "match" if p >= 0.5 else "mismatch"
            h_pred = "match" if (s_pred == "match" and c_pred == "match") else "mismatch"
            pred_rows.append({
                "id": r["id"], "split": split, "component": r["component"], "label": r["label"],
                "ssim": round(ssim[r["id"]], 6), "ssim_pred": s_pred,
                "cnn_p_match": p, "cnn_pred": c_pred, "hybrid_pred": h_pred,
                "change": r["change"],
                "design_image": f"dataset/samples/{r['id']}_design.png",
                "code_image": f"dataset/samples/{r['id']}_code.png",
            })

    # ---- metrics: every model sees exactly the same rows ----------------------------
    key = {"SSIM": "ssim_pred", "CNN": "cnn_pred", "Hybrid": "hybrid_pred"}
    metrics = []
    for split in EVAL_SPLITS:
        sub = [r for r in pred_rows if r["split"] == split]
        y = [r["label"] for r in sub]
        for m in MODELS:
            metrics.append(metrics_row(split, m, y, [r[key[m]] for r in sub]))
    for split in EVAL_SPLITS:   # sanity: same n for all models, totals equal sample count
        ns = {m["n"] for m in metrics if m["split"] == split}
        assert len(ns) == 1, ns

    # ---- write files ------------------------------------------------------------------
    p = backup_then_write_path(OUT / "predictions.csv")
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pred_rows[0]))
        w.writeheader()
        w.writerows(pred_rows)

    p = backup_then_write_path(OUT / "metrics.csv")
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics[0]))
        w.writeheader()
        for m in metrics:
            w.writerow({k: ("" if v is None else (round(v, 4) if isinstance(v, float) else v))
                        for k, v in m.items()})

    meta = {
        "positive_class": "mismatch",
        "ssim_threshold": SSIM_T, "ssim_threshold_rederived_from_train_plus_val": t_fit,
        "cnn_decision_rule": "p(match) >= 0.5", "checkpoint": "models/best.pt", "checkpoint_md5": ckpt_md5,
        "torch": torch.__version__,
        "splits": {s: {"components": sorted({r["component"] for r in pred_rows if r["split"] == s}),
                       "n": sum(r["split"] == s for r in pred_rows)} for s in EVAL_SPLITS},
        "caveats": [
            "val: best epoch was chosen on val, so the CNN val score is optimistic.",
            "test (form): error analysis was done on test before the hold-out existed, so test is less clean.",
            "Hybrid rule (match only if SSIM and CNN agree) was designed after seeing test errors: treat as exploratory.",
            "holdout (profile): never used for training, threshold selection, epoch selection or rule design.",
            "~57-65 of every 100 pairs per component are unique (duplicates exist); 1 pair is not exactly 1%.",
        ],
    }
    p = backup_then_write_path(OUT / "metrics.json")
    p.write_text(json.dumps({"meta": meta, "metrics": metrics}, indent=2), encoding="utf-8")

    figures(metrics, pred_rows)

    # ---- console summary --------------------------------------------------------------
    print("positive class = mismatch | TP=mismatch found, FN=MISSED BUG, FP=false alarm, TN=match ok")
    hdr = f"{'split':8s}{'model':8s}{'n':>4s}{'acc':>7s}{'prec':>7s}{'rec':>7s}{'F1':>7s}{'macroF1':>9s}   TP  FN  FP  TN"
    print(hdr)
    for m in metrics:
        f = lambda v: "  n/a " if v is None else f"{v:6.3f} "  # noqa: E731
        print(f"{m['split']:8s}{m['model']:8s}{m['n']:4d}{m['accuracy']:7.3f}"
              f"{f(m['precision_mismatch'])}{f(m['recall_mismatch'])}{f(m['f1_mismatch'])}{f(m['macro_f1']):>8s}"
              f"  {m['TP_mismatch_found']:3d} {m['FN_missed_bug']:3d} {m['FP_false_alarm']:3d} {m['TN_match_ok']:3d}")
    print(f"\nwrote {OUT}/ (predictions.csv, metrics.csv, metrics.json, confusion_matrices.png, comparison.png)")


# ------------------------------------------------------------------------------------
# Figures (palette: validated default categorical slots 1-3, light surface)
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"
C = {"SSIM": "#f47230", "CNN": "#257de0", "Hybrid": "#00b894"}   # orange / blue / aqua
SEQ = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#1b64be", "#0e3d7e"]


def figures(metrics, pred_rows):
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("seq_blue", SEQ)
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2})

    # 1) confusion matrices: rows = SSIM (baseline) / CNN (final), cols = split
    fig, axes = plt.subplots(2, 3, figsize=(9.2, 6.0), facecolor="white")
    names = {"val": "Validation (alert)", "test": "Test (form)", "holdout": "Hold-out (profile)"}
    key = {"SSIM": "ssim_pred", "CNN": "cnn_pred"}
    for i, model in enumerate(["SSIM", "CNN"]):
        for j, split in enumerate(EVAL_SPLITS):
            ax = axes[i][j]
            sub = [r for r in pred_rows if r["split"] == split]
            tp, fn, fp, tn = counts([r["label"] for r in sub], [r[key[model]] for r in sub])
            mat = [[tn, fp], [fn, tp]]   # rows: true match / true mismatch; cols: pred match / pred mismatch
            ax.imshow(mat, cmap=cmap, vmin=0, vmax=60)
            for a in range(2):
                for b in range(2):
                    v = mat[a][b]
                    ax.text(b, a, str(v), ha="center", va="center", fontsize=15,
                            color="white" if v > 30 else INK, fontweight="bold")
            ax.set_xticks([0, 1], ["match", "mismatch"])
            ax.set_yticks([0, 1], ["match", "mismatch"], rotation=90, va="center")
            ax.set_title(f"{'SSIM baseline' if model == 'SSIM' else 'CNN (final)'} - {names[split]}",
                         fontsize=9.5, color=INK)
            if j == 0:
                ax.set_ylabel("true label")
            if i == 1:
                ax.set_xlabel("predicted")
            for sp in ax.spines.values():
                sp.set_visible(False)
    fig.suptitle("Confusion matrices (counts of 100 pairs per split)", fontsize=11, color=INK)
    fig.tight_layout()
    path = backup_then_write_path(OUT / "confusion_matrices.png")
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)

    # 2) comparison bars: accuracy and F1 (mismatch) per split x model
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.8), facecolor="white", sharey=True)
    for ax, (col, title) in zip(axes, [("accuracy", "Accuracy"), ("f1_mismatch", "F1 (positive = mismatch)")]):
        w = 0.26
        for k, model in enumerate(MODELS):
            vals = [next(m[col] for m in metrics if m["split"] == s and m["model"] == model) for s in EVAL_SPLITS]
            xs = [x + (k - 1) * (w + 0.02) for x in range(3)]
            bars = ax.bar(xs, vals, w, color=C[model], label=model if model != "Hybrid" else "Hybrid (exploratory)")
            for x, v in zip(xs, vals):
                ax.text(x, v + 0.012, f"{v:.2f}", ha="center", va="bottom", fontsize=8, color=INK)
        ax.set_xticks(range(3), [names[s] for s in EVAL_SPLITS], fontsize=8.5)
        ax.set_ylim(0, 1.08)
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        ax.yaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(length=0)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, loc="upper center", ncol=3, fontsize=9, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    path = backup_then_write_path(OUT / "comparison.png")
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
