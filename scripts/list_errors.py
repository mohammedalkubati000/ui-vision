"""Stage 3/4 - list and export the CNN's incorrect predictions on val + test + holdout.

Run AFTER scripts/evaluate.py (it reads results/predictions.csv; nothing is re-predicted here):
    python scripts/evaluate.py
    python scripts/list_errors.py

Why pooled: the hold-out alone has only 19 CNN errors (< 20), so all three evaluation splits
are pooled. EVERY error is exported (no cap, no cherry-picking); `rank` orders them by how
confidently the CNN was wrong, and `top20_most_confident` marks the first 20 for the report.

Patterns below come from the metadata recorded when the pairs were generated (which CSS
variables were changed) plus the SSIM / CNN scores. They are statistics, NOT visual inspection.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
PRED = RES / "predictions.csv"


def main():
    if not PRED.exists():
        raise SystemExit("results/predictions.csv not found - run `python scripts/evaluate.py` first.")
    with open(PRED, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    errors = []
    for r in rows:
        if r["cnn_pred"] == r["label"]:
            continue
        p = float(r["cnn_p_match"])
        missed = r["label"] == "mismatch"          # true mismatch called match
        errors.append({
            "id": r["id"], "split": r["split"], "component": r["component"],
            "true_label": r["label"], "predicted_label": r["cnn_pred"],
            "error_type": "missed_bug" if missed else "false_alarm",
            "cnn_p_match": round(p, 4),
            "confidence_in_wrong_label": round(p if missed else 1 - p, 4),
            "ssim": round(float(r["ssim"]), 4), "ssim_pred": r["ssim_pred"],
            "ssim_also_wrong": "yes" if r["ssim_pred"] != r["label"] else "no",
            "change": r["change"], "design_image": r["design_image"], "code_image": r["code_image"],
        })
    errors.sort(key=lambda e: (-e["confidence_in_wrong_label"], e["id"]))
    for i, e in enumerate(errors, 1):
        e["rank"] = i
        e["top20_most_confident"] = "yes" if i <= 20 else "no"
    cols = ["rank", "top20_most_confident", "id", "split", "component", "true_label", "predicted_label",
            "error_type", "cnn_p_match", "confidence_in_wrong_label", "ssim", "ssim_pred",
            "ssim_also_wrong", "change", "design_image", "code_image"]
    with open(RES / "errors_cnn.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(errors)

    # ---------------------------------------------------------------- console report
    n = len(errors)
    print(f"CNN errors on val+test+holdout: {n} (>= 20 required: {'OK' if n >= 20 else 'NOT ENOUGH - reporting honestly'})")
    uniq = len({(e["component"], e["change"]) for e in errors})
    print(f"unique (component, change) pairs among them: {uniq}  (identical rendering inputs are counted once per row)")

    print("\n== errors by split and type ==")
    by = Counter((e["split"], e["error_type"]) for e in errors)
    for split in ("val", "test", "holdout"):
        print(f"  {split:8s} missed_bug={by[(split, 'missed_bug')]:2d}  false_alarm={by[(split, 'false_alarm')]:2d}")

    both = sum(e["ssim_also_wrong"] == "yes" for e in errors)
    print(f"\n== agreement with the SSIM baseline == \n  CNN wrong & SSIM also wrong: {both}   CNN wrong & SSIM right: {n - both}")
    print(f"  (the opposite: SSIM wrong & CNN right on {sum(r['ssim_pred'] != r['label'] and r['cnn_pred'] == r['label'] for r in rows)} pairs)")

    # per-property and per-size patterns -- from generation metadata only
    pattern_rows = []

    def table(title, subset_all, subset_err, kind):
        tot, bad = Counter(), Counter()
        for r in subset_all:
            for k in json.loads(r["change"]):
                tot[k] += 1
        for r in subset_err:
            for k in json.loads(r["change"]):
                bad[k] += 1
        print(f"\n== {title} ==")
        for k in sorted(tot):
            rate = bad[k] / tot[k]
            print(f"  {k:12s} wrong {bad[k]:2d} / {tot[k]:2d}  ({rate:.0%})")
            pattern_rows.append({"analysis": title, "key": k, "wrong": bad[k], "total": tot[k], "rate": round(rate, 4)})

    mm = [r for r in rows if r["label"] == "mismatch"]
    mm_err = [r for r in mm if r["cnn_pred"] == "match"]
    table("missed bugs: CNN said match on a true mismatch, by changed CSS variable (pooled)", mm, mm_err, "mm")
    ma = [r for r in rows if r["label"] == "match"]
    ma_err = [r for r in ma if r["cnn_pred"] == "mismatch"]
    table("false alarms: CNN said mismatch on a true match, by perturbed CSS variable (pooled)", ma, ma_err, "ma")
    print("  (one pair can change several variables, so the rows overlap and do not sum to the error count)")

    print("\n== missed-bug rate by number of CSS variables changed in the mismatch ==")
    tot, bad = Counter(), Counter()
    for r in mm:
        k = min(len(json.loads(r["change"])), 3)
        tot[k] += 1
        bad[k] += r["cnn_pred"] == "match"
    for k in sorted(tot):
        lab = f"{k}" if k < 3 else "3+"
        print(f"  {lab:>2s} variable(s): missed {bad[k]:2d} / {tot[k]:2d}  ({bad[k] / tot[k]:.0%})")
        pattern_rows.append({"analysis": "missed-bug rate by number of changed variables", "key": lab,
                             "wrong": bad[k], "total": tot[k], "rate": round(bad[k] / tot[k], 4)})

    # exact (variable=value) settings that repeat among the errors: errors / all pairs of the same split+label
    print("\n== repeated (variable=value) settings among errors (>= 3 errors), errors / all pairs with that setting "
          "in the same split and true label ==")
    pool = Counter()
    for r in rows:
        for k, v in json.loads(r["change"]).items():
            pool[(r["split"], r["label"], k, v)] += 1
    rep = Counter()
    for e in errors:
        for k, v in json.loads(e["change"]).items():
            rep[(e["split"], e["true_label"], k, v)] += 1
    for (sp, lab, k, v), c in sorted(rep.items(), key=lambda kv: -kv[1]):
        if c >= 3:
            t = pool[(sp, lab, k, v)]
            print(f"  {sp:8s} true={lab:8s} {k}={v:6s} wrong {c:2d} / {t:2d}  ({c / t:.0%})")
            pattern_rows.append({"analysis": f"repeated setting: {sp}/{lab}", "key": f"{k}={v}",
                                 "wrong": c, "total": t, "rate": round(c / t, 4)})

    caught = [float(r["ssim"]) for r in mm if r["cnn_pred"] == "mismatch"]
    missed = [float(r["ssim"]) for r in mm_err]
    avg = lambda v: sum(v) / len(v) if v else float("nan")  # noqa: E731
    print(f"\n== SSIM of true mismatches == mean SSIM when CNN caught it: {avg(caught):.3f} (n={len(caught)}); "
          f"when CNN missed it: {avg(missed):.3f} (n={len(missed)})")

    fa_p = [e["cnn_p_match"] for e in errors if e["error_type"] == "false_alarm"]
    mb_p = [e["cnn_p_match"] for e in errors if e["error_type"] == "missed_bug"]
    print(f"== CNN p(match) on its errors == false alarms: mean {avg(fa_p):.2f} (n={len(fa_p)});  "
          f"missed bugs: mean {avg(mb_p):.2f} (n={len(mb_p)})")

    with open(RES / "error_patterns.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["analysis", "key", "wrong", "total", "rate"])
        w.writeheader()
        w.writerows(pattern_rows)

    print(f"\n== top 20 most confident CNN errors (all {n} are in results/errors_cnn.csv) ==")
    for e in errors[:20]:
        print(f"{e['rank']:2d}. {e['id']:12s} {e['split']:7s} true={e['true_label']:8s} pred={e['predicted_label']:8s} "
              f"p(match)={e['cnn_p_match']:.2f} ssim={e['ssim']:.3f} ssim_also_wrong={e['ssim_also_wrong']:3s} {e['change']}")
    print("\nwrote results/errors_cnn.csv and results/error_patterns.csv")
    print("NOTE: patterns are metadata statistics; no manual visual inspection is claimed here.")


if __name__ == "__main__":
    main()
