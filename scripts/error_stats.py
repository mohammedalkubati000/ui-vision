"""Stage 4 - duplicate-pair and per-setting statistics behind the error analysis (read-only on dataset/).

Run after evaluate.py:   python scripts/error_stats.py

Duplicates are detected from the IMAGES (md5 of the design+code PNG pair), not from the `change`
text, so a different key order in the JSON can not fake a "unique" pair.

Outputs:
    results/error_stats.json        unique-pair counts and duplicate-adjusted accuracy per split/model
    results/error_value_table.csv   single-variable mismatches: CNN/SSIM misses per (variable=value)
    results/identical_renders.csv   code images that are pixel-identical although their `change` differs
"""
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"


def wilson(k, n, z=1.96):
    """95% Wilson score interval for k successes out of n."""
    ph, d = k / n, 1 + z * z / n
    centre = ph + z * z / (2 * n)
    half = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return round((centre - half) / d, 4), round((centre + half) / d, 4)


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value from the discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def md5(rel):
    return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()


def main():
    with open(RES / "predictions.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["pair_hash"] = md5(r["design_image"]) + md5(r["code_image"])
        r["code_hash"] = md5(r["code_image"])

    # 1) duplicates + duplicate-adjusted accuracy (one row per distinct rendered pair)
    stats = {}
    for split in ("val", "test", "holdout"):
        sub = [r for r in rows if r["split"] == split]
        uniq = {}
        for r in sub:
            uniq.setdefault((r["pair_hash"], r["label"]), r)
        # a pair hash must never carry two different labels
        assert len({r["pair_hash"] for r in sub}) == len({(r["pair_hash"], r["label"]) for r in sub})
        us = list(uniq.values())
        acc = lambda rs, c: sum(x[c] == x["label"] for x in rs) / len(rs)  # noqa: E731
        stats[split] = {
            "rows": len(sub), "unique_rendered_pairs": len(us),
            "accuracy_all_rows": {m: round(acc(sub, c), 4) for m, c in
                                  [("SSIM", "ssim_pred"), ("CNN", "cnn_pred"), ("Hybrid", "hybrid_pred")]},
            "accuracy_unique_pairs": {m: round(acc(us, c), 4) for m, c in
                                      [("SSIM", "ssim_pred"), ("CNN", "cnn_pred"), ("Hybrid", "hybrid_pred")]},
        }
    # paired comparison CNN vs SSIM on the SAME rows (duplicates counted as separate rows, which
    # overstates significance - treat p-values as optimistic)
    for split in ("val", "test", "holdout"):
        sub = [r for r in rows if r["split"] == split]
        k_c = sum(r["cnn_pred"] == r["label"] for r in sub)
        k_s = sum(r["ssim_pred"] == r["label"] for r in sub)
        only_c = sum(r["cnn_pred"] == r["label"] and r["ssim_pred"] != r["label"] for r in sub)
        only_s = sum(r["cnn_pred"] != r["label"] and r["ssim_pred"] == r["label"] for r in sub)
        stats[split]["accuracy_95ci_wilson"] = {"CNN": wilson(k_c, len(sub)), "SSIM": wilson(k_s, len(sub))}
        stats[split]["paired_cnn_vs_ssim"] = {
            "cnn_only_correct": only_c, "ssim_only_correct": only_s,
            "mcnemar_exact_p_two_sided": round(mcnemar_exact(only_c, only_s), 4)}
    errs = [r for r in rows if r["cnn_pred"] != r["label"]]
    stats["cnn_errors"] = {"rows": len(errs), "unique_rendered_pairs": len({r["pair_hash"] for r in errs})}
    (RES / "error_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    # 2) single-variable mismatches by (variable=value)
    tot, cnn_bad, ssim_bad, comps = Counter(), Counter(), Counter(), defaultdict(set)
    for r in rows:
        ch = json.loads(r["change"])
        if r["label"] == "mismatch" and len(ch) == 1:
            k = next(iter(ch.items()))
            tot[k] += 1
            cnn_bad[k] += r["cnn_pred"] == "match"
            ssim_bad[k] += r["ssim_pred"] == "match"
            comps[k].add(r["component"])
    with open(RES / "error_value_table.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["variable", "value", "rows", "cnn_missed", "ssim_missed", "components"])
        for (var, val) in sorted(tot, key=lambda k: (k[0], k[1])):
            w.writerow([var, val, tot[(var, val)], cnn_bad[(var, val)], ssim_bad[(var, val)],
                        ";".join(sorted(comps[(var, val)]))])

    # 3) different `change`, byte-identical code image (within one component)
    by = defaultdict(lambda: defaultdict(set))
    for r in rows:
        by[(r["component"], r["code_hash"])][r["change"]].add(r["id"])
    with open(RES / "identical_renders.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["component", "different_change_values_same_image", "example_ids"])
        for (comp, _h), chs in sorted(by.items()):
            single = {c for c in chs if len(json.loads(c)) == 1}
            if len(single) > 1:
                w.writerow([comp, " | ".join(sorted(single)),
                            ";".join(sorted(min(chs[c]) for c in sorted(single)))])

    print(json.dumps(stats, indent=2))
    print("wrote results/error_stats.json, error_value_table.csv, identical_renders.csv")


if __name__ == "__main__":
    main()
