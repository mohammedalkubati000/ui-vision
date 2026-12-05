"""
One command for all results: SSIM vs CNN vs Hybrid on validation, test and the clean hold-out.

    python scripts/evaluate.py                       # uses models/best.pt
    python scripts/evaluate.py --models models/seed0.pt models/seed1.pt models/seed2.pt

Writes:
    results/metrics.json            every number in one file
    results/accuracy.png            bar chart for the report / slides
    results/confusion_holdout.png   confusion counts on the hold-out
    results/errors_by_property.png  which CSS changes each method misses (test split)
Replaces the separate hybrid_eval.py / error_analysis.py runs (those still work).
"""
import argparse
import csv
import json
from collections import Counter
from statistics import mean, pstdev

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch

from uivision import (CNN_T, LABELS, MODEL_PATH, ROOT, SAMPLES, SPLIT, SSIM_T,
                      load, load_model, match_probs, ssim_score)

parser = argparse.ArgumentParser()
parser.add_argument("--models", nargs="+", default=[str(MODEL_PATH)])
args = parser.parse_args()

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
SPLITS = ["val", "test", "holdout"]

with open(LABELS, encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f) if SPLIT[r["component"]] in SPLITS]

print(f"Scoring {len(rows)} pairs...")
ssim = {}
for r in rows:
    d = cv2.imread(str(SAMPLES / f"{r['id']}_design.png"))
    c = cv2.imread(str(SAMPLES / f"{r['id']}_code.png"))
    ssim[r["id"]] = float(ssim_score(d, c))
A = torch.stack([load(SAMPLES / f"{r['id']}_design.png") for r in rows])
B = torch.stack([load(SAMPLES / f"{r['id']}_code.png") for r in rows])
truth = [r["label"] == "match" for r in rows]


def counts(pred, idx):
    c = Counter()
    for i in idx:
        p, t = pred[i], truth[i]
        c["match_ok" if p and t else "mismatch_ok" if not p and not t else "missed_bug" if p else "false_alarm"] += 1
    c = dict(c)
    c["acc"] = round((c.get("match_ok", 0) + c.get("mismatch_ok", 0)) / len(idx), 4)
    return c


ssim_pred = [ssim[r["id"]] >= SSIM_T for r in rows]
per_model = []
for path in args.models:
    probs = match_probs(load_model(path), A, B).tolist()
    cnn_pred = [p >= CNN_T for p in probs]
    hyb_pred = [a and b for a, b in zip(cnn_pred, ssim_pred)]
    res = {}
    for split in SPLITS:
        idx = [i for i, r in enumerate(rows) if SPLIT[r["component"]] == split]
        res[split] = {"SSIM": counts(ssim_pred, idx), "CNN": counts(cnn_pred, idx), "Hybrid": counts(hyb_pred, idx)}
    per_model.append({"model": path, "results": res, "cnn_pred": cnn_pred})
    print(f"\n== {path} ==")
    for split in SPLITS:
        print(f"  {split:8s} " + "  ".join(f"{m}={res[split][m]['acc']:.0%}" for m in ("SSIM", "CNN", "Hybrid")))

# Mean and spread over models (only meaningful with several seeds).
summary = {}
for split in SPLITS:
    summary[split] = {}
    for m in ("SSIM", "CNN", "Hybrid"):
        accs = [pm["results"][split][m]["acc"] for pm in per_model]
        summary[split][m] = {"mean": round(mean(accs), 4), "std": round(pstdev(accs), 4), "runs": accs}

# Errors by CSS property on the test split (first model).
by_prop = {}
cnn0 = per_model[0]["cnn_pred"]
for i, r in enumerate(rows):
    if SPLIT[r["component"]] != "test" or r["label"] != "mismatch":
        continue
    for prop in json.loads(r["change"]):
        e = by_prop.setdefault(prop.lstrip("-"), {"pairs": 0, "cnn_missed": 0, "ssim_missed": 0})
        e["pairs"] += 1
        e["cnn_missed"] += int(cnn0[i])
        e["ssim_missed"] += int(ssim_pred[i])

metrics = {
    "ssim_threshold": SSIM_T,
    "models": [pm["model"] for pm in per_model],
    "per_model": [{"model": pm["model"], "results": pm["results"]} for pm in per_model],
    "summary": summary,
    "test_errors_by_property": by_prop,
}
(OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))

# ---------- figures (simple, readable, colour-blind safe) ----------
COL = {"SSIM": "#8C8C8C", "CNN": "#2F6DB3", "Hybrid": "#E08A2E"}
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})

fig, ax = plt.subplots(figsize=(8, 4.2))
names = {"val": "Validation\n(alert)", "test": "Test\n(form)", "holdout": "Hold-out\n(profile, clean)"}
for k, m in enumerate(("SSIM", "CNN", "Hybrid")):
    xs = [j + (k - 1) * 0.26 for j in range(len(SPLITS))]
    ys = [summary[s][m]["mean"] * 100 for s in SPLITS]
    err = [summary[s][m]["std"] * 100 for s in SPLITS] if len(per_model) > 1 else None
    bars = ax.bar(xs, ys, 0.25, yerr=err, color=COL[m], label=m, capsize=3)
    for b, y in zip(bars, ys):
        ax.text(b.get_x() + b.get_width() / 2, y + 1, f"{y:.0f}", ha="center", fontsize=10)
ax.set_xticks(range(len(SPLITS)), [names[s] for s in SPLITS])
ax.set_ylabel("Accuracy (%)")
ax.set_ylim(0, 105)
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.12))
fig.tight_layout()
fig.savefig(OUT / "accuracy.png", dpi=160)

fig, axes = plt.subplots(1, 3, figsize=(10, 3.4))
for ax, m in zip(axes, ("SSIM", "CNN", "Hybrid")):
    c = per_model[0]["results"]["holdout"][m]
    grid = [[c.get("match_ok", 0), c.get("false_alarm", 0)], [c.get("missed_bug", 0), c.get("mismatch_ok", 0)]]
    ax.imshow(grid, cmap="Blues", vmin=0, vmax=50)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, grid[i][j], ha="center", va="center", fontsize=16,
                    color="white" if grid[i][j] > 30 else "#1b1b1b")
    ax.set_xticks([0, 1], ["said\nmatch", "said\nmismatch"])
    ax.set_yticks([0, 1], ["really match", "really mismatch"])
    ax.set_title(f"{m}: {c['acc']:.0%}")
fig.suptitle("Hold-out (profile, 100 pairs) — off-diagonal = errors")
fig.tight_layout()
fig.savefig(OUT / "confusion_holdout.png", dpi=160)

fig, ax = plt.subplots(figsize=(8, 4))
props = sorted(by_prop)
xs = range(len(props))
ax.bar([x - 0.2 for x in xs], [by_prop[p]["ssim_missed"] for p in props], 0.4, color=COL["SSIM"], label="SSIM missed")
ax.bar([x + 0.2 for x in xs], [by_prop[p]["cnn_missed"] for p in props], 0.4, color=COL["CNN"], label="CNN missed")
ax.set_xticks(list(xs), [f"{p}\n({by_prop[p]['pairs']} pairs)" for p in props])
ax.set_ylabel("Bugs missed (test split)")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT / "errors_by_property.png", dpi=160)

print(f"\nSaved results/metrics.json and 3 figures in {OUT}")
