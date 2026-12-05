import csv
import json
from collections import Counter

import torch

from uivision import ROOT, SAMPLES, SSIM_T, SiameseNet, load, prep


model = SiameseNet()
model.load_state_dict(torch.load(ROOT / "models" / "best.pt"))
model.eval()

with open(ROOT / "dataset" / "baseline_results.csv", encoding="utf-8") as f:
    ssim = {r["id"]: float(r["ssim"]) for r in csv.DictReader(f)}

with open(ROOT / "dataset" / "labels.csv", encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f) if r["component"] == "form"]

A = torch.stack([load(SAMPLES / f"{r['id']}_design.png") for r in rows])
B = torch.stack([load(SAMPLES / f"{r['id']}_code.png") for r in rows])
with torch.no_grad():
    pred = torch.cat([model(prep(A[i:i + 32]), prep(B[i:i + 32])).argmax(1)
                      for i in range(0, len(A), 32)])

total, cnn_miss, ssim_miss = Counter(), Counter(), Counter()
print("== mismatch فاتت الـ CNN ==")
for r, p in zip(rows, pred):
    if r["label"] != "mismatch":
        continue
    change = json.loads(r["change"])
    cnn_missed = p.item() == 1
    ssim_missed = ssim[r["id"]] >= SSIM_T
    for prop in change:
        total[prop] += 1
        cnn_miss[prop] += cnn_missed
        ssim_miss[prop] += ssim_missed
    if cnn_missed:
        print(f"{r['id']}  ssim={ssim[r['id']]:.3f}  {r['change']}")

print("\n== حسب الخاصية: (عدد الـ mismatch اللي فيها) / فاتت الـ CNN / فاتت SSIM ==")
for prop in sorted(total):
    print(f"{prop:12s} total={total[prop]:2d}  CNN missed={cnn_miss[prop]:2d}  SSIM missed={ssim_miss[prop]:2d}")