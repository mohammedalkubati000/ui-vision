"""
Train the Siamese ResNet18 on the train components, keep the best epoch on validation.

    python scripts/train_cnn.py                         # seed 0 -> models/best.pt (same as before)
    python scripts/train_cnn.py --seed 1 --out models/seed1.pt

Needs internet the first time (downloads the ImageNet weights of ResNet18).
About 5-10 minutes on a laptop CPU.
"""
import argparse
import csv
import time

import numpy as np
import torch
import torch.nn as nn

from uivision import LABELS, MODEL_PATH, ROOT, SAMPLES, SPLIT, SiameseNet, load, prep

parser = argparse.ArgumentParser()
parser.add_argument("--seed", type=int, default=0)
parser.add_argument("--out", default=str(MODEL_PATH))
parser.add_argument("--epochs", type=int, default=8)
args = parser.parse_args()

torch.manual_seed(args.seed)
np.random.seed(args.seed)

BATCH = 16
LR = 1e-4
OUT = ROOT / args.out if not args.out.startswith("/") else args.out
(ROOT / "models").mkdir(exist_ok=True)

print("Loading images...")
raw = {s: ([], [], []) for s in ("train", "val", "test", "holdout")}
with open(LABELS, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        A, B, Y = raw[SPLIT[row["component"]]]
        A.append(load(SAMPLES / f"{row['id']}_design.png"))
        B.append(load(SAMPLES / f"{row['id']}_code.png"))
        Y.append(1 if row["label"] == "match" else 0)   # 1 = match, 0 = mismatch

data = {k: (torch.stack(v[0]), torch.stack(v[1]), torch.tensor(v[2])) for k, v in raw.items() if v[2]}
for k, v in data.items():
    print(f"{k}: {len(v[2])} pairs")


@torch.no_grad()
def predict(model, A, B):
    model.eval()
    return torch.cat([model(prep(A[i:i + 32]), prep(B[i:i + 32])).argmax(1) for i in range(0, len(A), 32)])


def confusion(pred, y):
    return {
        "acc": (pred == y).float().mean().item(),
        "match_ok": ((pred == 1) & (y == 1)).sum().item(),
        "mismatch_ok": ((pred == 0) & (y == 0)).sum().item(),
        "missed_bug": ((pred == 1) & (y == 0)).sum().item(),
        "false_alarm": ((pred == 0) & (y == 1)).sum().item(),
    }


model = SiameseNet(pretrained=True)
opt = torch.optim.AdamW(model.parameters(), lr=LR)
loss_fn = nn.CrossEntropyLoss()

A_tr, B_tr, Y_tr = data["train"]
A_va, B_va, Y_va = data["val"]
best_val, best_epoch = 0.0, 0

for epoch in range(1, args.epochs + 1):
    t0 = time.time()
    model.train()
    # Keep BatchNorm statistics from ImageNet. Without this the model collapsed to one class.
    for m in model.backbone.modules():
        if isinstance(m, nn.BatchNorm2d):
            m.eval()
    perm = torch.randperm(len(Y_tr))
    total_loss = 0.0
    for i in range(0, len(perm), BATCH):
        idx = perm[i:i + BATCH]
        out = model(prep(A_tr[idx]), prep(B_tr[idx]))
        loss = loss_fn(out, Y_tr[idx])
        opt.zero_grad()
        loss.backward()
        opt.step()
        total_loss += loss.item() * len(idx)

    pv = predict(model, A_va, B_va)
    val_acc = (pv == Y_va).float().mean().item()
    print(f"epoch {epoch}/{args.epochs}  loss={total_loss / len(Y_tr):.4f}  val_acc={val_acc:.2%}  "
          f"val predicted_match={pv.float().mean().item():.0%}  ({time.time() - t0:.0f}s)")

    if val_acc > best_val:
        best_val, best_epoch = val_acc, epoch
        torch.save(model.state_dict(), OUT)

print(f"\nbest val_acc = {best_val:.2%} (epoch {best_epoch}) -> saved {OUT}")

# Final scores: test and the clean hold-out, each measured once with the best epoch.
model.load_state_dict(torch.load(OUT, weights_only=True))
for split in ("test", "holdout"):
    if split in data:
        A, B, Y = data[split]
        c = confusion(predict(model, A, B), Y)
        print(f"{split.upper():8s} acc={c['acc']:.2%}  match_ok={c['match_ok']}  mismatch_ok={c['mismatch_ok']}  "
              f"missed_bug={c['missed_bug']}  false_alarm={c['false_alarm']}")
