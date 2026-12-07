"""Collects every number used in the final report from results/ into report/report_data.json.
Nothing is recomputed from scratch except simple counts over results/*.csv."""
import csv, json
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "results"
metrics = list(csv.DictReader(open(R / "metrics.csv", encoding="utf-8")))
st = json.load(open(R / "error_stats.json"))
pred = list(csv.DictReader(open(R / "predictions.csv", encoding="utf-8")))
vt = list(csv.DictReader(open(R / "error_value_table.csv", encoding="utf-8")))
tab = {r["case"]: r for r in csv.DictReader(open(R / "error_analysis_table.csv", encoding="utf-8"))}
f2 = lambda x: f"{float(x):.2f}"
D = {"metrics": {}, "stats": {}, "errors": []}
for r in metrics:
    D["metrics"].setdefault(r["split"], {})[r["model"]] = {
        "acc": f2(r["accuracy"]), "prec": f2(r["precision_mismatch"]), "rec": f2(r["recall_mismatch"]),
        "f1": f2(r["f1_mismatch"]), "tp": r["TP_mismatch_found"], "fn": r["FN_missed_bug"],
        "fp": r["FP_false_alarm"], "tn": r["TN_match_ok"]}
for s in ("val", "test", "holdout"):
    x = st[s]
    D["stats"][s] = {"rows": x["rows"], "distinct": x["unique_rendered_pairs"],
        "cnn_raw": f2(x["accuracy_all_rows"]["CNN"]), "ssim_raw": f2(x["accuracy_all_rows"]["SSIM"]),
        "cnn_adj": f2(x["accuracy_unique_pairs"]["CNN"]), "ssim_adj": f2(x["accuracy_unique_pairs"]["SSIM"]),
        "ci_cnn": "%.2f-%.2f" % tuple(x["accuracy_95ci_wilson"]["CNN"]),
        "ci_ssim": "%.2f-%.2f" % tuple(x["accuracy_95ci_wilson"]["SSIM"]),
        "p": x["paired_cnn_vs_ssim"]["mcnemar_exact_p_two_sided"],
        "cnn_only": x["paired_cnn_vs_ssim"]["cnn_only_correct"], "ssim_only": x["paired_cnn_vs_ssim"]["ssim_only_correct"]}
err = [r for r in pred if r["cnn_pred"] != r["label"]]
D["counts"] = {"err_rows": len(err),
    "err_val": sum(r["split"] == "val" for r in err), "err_test": sum(r["split"] == "test" for r in err),
    "err_holdout": sum(r["split"] == "holdout" for r in err),
    "missed": sum(r["label"] == "mismatch" for r in err), "false_alarm": sum(r["label"] == "match" for r in err),
    "cases": len(tab), "distinct_images": st["cnn_errors"]["unique_rendered_pairs"],
    "also_ssim_wrong": sum(r["ssim_pred"] != r["label"] for r in err)}
def agg(var, vals=None):
    s = [r for r in vt if r["variable"] == var and (vals is None or r["value"] in vals)]
    return {"rows": sum(int(r["rows"]) for r in s), "cnn": sum(int(r["cnn_missed"]) for r in s), "ssim": sum(int(r["ssim_missed"]) for r in s)}
D["patterns"] = {"weight": agg("--weight"), "fs20": agg("--font-size", ["20px"]), "fs_ok": agg("--font-size", ["11px", "13px", "24px"]),
                 "radius": agg("--radius"), "bg": agg("--bg")}
def padstat(splits, only23=False):
    m = [r for r in pred if r["split"] in splits and r["label"] == "match" and "--pad" in json.loads(r["change"])
         and (not only23 or json.loads(r["change"])["--pad"] == "23px")]
    return {"n": len(m), "flagged": sum(r["cnn_pred"] == "mismatch" for r in m)}
D["pad"] = {"valtest": padstat(("val", "test")), "holdout": padstat(("holdout",)), "p23": padstat(("holdout",), True)}
D["miss_p_match_mean"] = round(sum(float(r["cnn_p_match"]) for r in err if r["label"] == "mismatch") / D["counts"]["missed"], 2)
SEL = ["E01", "E22", "E02", "E03", "E27", "E05", "E07", "E13", "E16", "E14"]
BRIEF = {"E01": "Heading lighter in code; rest unchanged", "E22": "Name line regular weight vs bold; rest unchanged",
 "E02": "Text larger, body wraps to two lines, box taller", "E03": "Label larger, fields slightly lower, card taller",
 "E27": "Text clearly smaller; card size unchanged", "E05": "Card clearly larger with more padding; larger label",
 "E07": "Card smaller, tighter padding, square corners", "E13": "Looks identical; code card 2 px smaller",
 "E16": "Looks identical; code card 2 px smaller (padding is the only change)", "E14": "Looks identical; code card 2 px smaller (SSIM also below threshold)"}
for c in SEL:
    r = tab[c]
    D["errors"].append({"case": c, "split": r["source"].split(" /")[0], "type": r["error_type"],
        "change": r["generation_property"].replace("--", ""), "cnn": f"{float(r['cnn_p_match']):.3f} → {r['cnn_verdict']}",
        "ssim": f"{float(r['ssim']):.3f} → {r['ssim_verdict']}", "brief": BRIEF[c]})
json.dump(D, open(Path(__file__).resolve().parent / "report_data.json", "w", encoding="utf-8"), indent=1)
print(json.dumps({k: D[k] for k in ("counts", "patterns", "pad", "miss_p_match_mean")}, indent=1))
