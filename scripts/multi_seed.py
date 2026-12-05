"""
Is the CNN result stable? Train with 3 different seeds and report mean ± spread.

    python scripts/multi_seed.py            # seeds 0 1 2  (about 15-30 min on a CPU)
    python scripts/multi_seed.py 0 1 2 3 4

Each run is saved as models/seed<N>.pt (models/best.pt is not touched).
At the end it runs evaluate.py on all of them, so results/metrics.json has the mean and std.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
seeds = [int(s) for s in sys.argv[1:]] or [0, 1, 2]
paths = []
for s in seeds:
    out = f"models/seed{s}.pt"
    print(f"\n######## seed {s} ########")
    subprocess.run([sys.executable, str(HERE / "train_cnn.py"), "--seed", str(s), "--out", out], check=True)
    paths.append(out)

subprocess.run([sys.executable, str(HERE / "evaluate.py"), "--models", *[str(HERE.parent / p) for p in paths]], check=True)
