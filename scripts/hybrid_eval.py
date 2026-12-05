import csv

import torch

from uivision import ROOT, SAMPLES, SSIM_T, SiameseNet, load, prep

SPLIT = {"alert": "val", "form": "test", "profile": "holdout"}


model = SiameseNet()
model.load_state_dict(torch.load(ROOT / "models" / "best.pt"))
model.eval()

with open(ROOT / "dataset" / "baseline_results.csv", encoding="utf-8") as f:
    ssim = {r["id"]: float(r["ssim"]) for r in csv.DictReader(f)}

with open(ROOT / "dataset" / "labels.csv", encoding="utf-8") as f:
    all_rows = list(csv.DictReader(f))


def report(name, y, pred):
    acc = (pred == y).float().mean().item()
    tp = ((pred == 1) & (y == 1)).sum().item()
    tn = ((pred == 0) & (y == 0)).sum().item()
    fp = ((pred == 1) & (y == 0)).sum().item()
    fn = ((pred == 0) & (y == 1)).sum().item()
    print(f"  {name:8s} acc={acc:.2%}  TP={tp} TN={tn} FP(missed bug)={fp} FN(false alarm)={fn}")


for comp, split in SPLIT.items():
    rows = [r for r in all_rows if r["component"] == comp]
    A = torch.stack([load(SAMPLES / f"{r['id']}_design.png") for r in rows])
    B = torch.stack([load(SAMPLES / f"{r['id']}_code.png") for r in rows])
    y = torch.tensor([1 if r["label"] == "match" else 0 for r in rows])

    with torch.no_grad():
        cnn = torch.cat([model(prep(A[i:i + 32]), prep(B[i:i + 32])).argmax(1)
                         for i in range(0, len(A), 32)])
    ssim_pred = torch.tensor([1 if ssim[r["id"]] >= SSIM_T else 0 for r in rows])
    hybrid = cnn & ssim_pred   # match فقط لو الاثنين قالوا match

    print(f"\n== {split} ({comp}) ==")
    report("SSIM", y, ssim_pred)
    report("CNN", y, cnn)
    report("Hybrid", y, hybrid)