# UI-Vision: does the code look like the design?

**COMP 491 Computer Vision · Course project** · Mohammed Alkubati · November–December 2026

You give UI-Vision two pictures:

1. the **design** (for example a Figma export), and
2. a **screenshot of the coded page**.

It answers **High Match** (ready to ship) or **Visual Mismatch** (needs a fix), and shows **where** the pictures differ.

![Dashboard: a colour bug that SSIM misses and the CNN catches](docs/screenshots/dashboard-colour-bug.png)

---

## Quick start (about 5 minutes)

The trained model (`models/best.pt`) and the dataset are already in the repository, so you can try it right away.

```powershell
# 1. Python side (once)
python -m venv venv
venv\Scripts\activate                # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

# 2. Start the API (keep this window open)
uvicorn api:app --app-dir scripts --port 8000

# 3. Start the dashboard (new window)
cd dashboard
npm install
npm run dev
```

Open **http://localhost:3000** and press one of the **example** buttons. No pictures of your own needed.

Command line, without the dashboard:

```powershell
python scripts/predict.py dataset/samples/profile_0001_design.png dataset/samples/profile_0001_code.png --save diff.png
```

---

## 1. The idea in simple words

**Problem.** Front-end developers and designers compare the coded page with the design by eye. Small bugs (wrong padding, colour, font weight, corner radius, font size) are easy to miss.

**Question of the project.** The classic tool for comparing two images is **SSIM** (structural similarity). Where does it fail, and can a small **CNN** do better?

**Computer vision task.** Binary **image-pair classification**: match or mismatch. Plus a simple **difference map** that shows where the pixels changed.

## 2. How it works

| Part | What it does |
|---|---|
| **Dataset generator** (`generate.py`) | Each UI component is an HTML page controlled by CSS variables. Playwright takes a screenshot with the default values (the *design*) and one with changed values (the *code*). Tiny changes → `match`, clear changes → `mismatch`. |
| **Baseline: SSIM** | Grayscale SSIM score. `match` if score ≥ **0.921** (threshold chosen on train + validation only). |
| **Main model: Siamese ResNet18** | Both images go through the **same** ResNet18 (ImageNet weights). The head compares the two feature vectors (`|fa − fb|` and `fa · fb`) and outputs match / mismatch. |
| **Difference map** (new) | Combines the SSIM map (shape, spacing, text) with a colour distance in Lab space (SSIM is grayscale and misses some colours). Changed areas get a red box. |
| **API + dashboard** | FastAPI `POST /compare` and a Next.js + Tailwind page with example buttons. |

The **final verdict comes from the CNN**, because it was more accurate on the clean hold-out (81% vs 74%). SSIM is shown next to it, and the dashboard warns you when the two disagree.

## 3. Dataset

- 6 component types: `card`, `button`, `navbar`, `alert`, `form`, `profile`.
- 100 pairs each (50 match, 50 mismatch) = **600 pairs**, all synthetic.
- **Match:** tiny changes a designer would not notice (±1 px padding or radius, ±3 per colour channel, ±0.5 px font size) or none.
- **Mismatch:** 1 or 2 clear changes among padding, background colour, font weight, corner radius and font size. New colours are at least 90 RGB units away from the original blue.
- Labels in `dataset/labels.csv` (`id, component, label, change`).

**Split by component type** (so the model is always tested on a component it never saw):

| Split | Components | Pairs |
|---|---|---|
| Train | card, button, navbar | 300 |
| Validation | alert | 100 |
| Test | form | 100 |
| **Hold-out** | **profile** | **100** |

`profile` was added **after** the first results and nothing was tuned on it. It is the only fully clean test.

## 4. Results

Produced by `python scripts/evaluate.py` → `results/metrics.json` and the figures below.

![Accuracy per split](results/accuracy.png)

| Split | SSIM | CNN | Hybrid | Read this first |
|---|---|---|---|---|
| Validation (alert) | 80% | 97% | 89% | Best CNN epoch was picked here → optimistic |
| Test (form) | 87% | 84% | 99% | Hybrid rule was designed after looking at these errors → optimistic |
| **Hold-out (profile)** | **74%** | **81%** | **80%** | **Clean: nothing tuned on it** |

![Confusion counts on the hold-out](results/confusion_holdout.png)

**What we can honestly say**

- On a component type it never saw, the CNN beat SSIM by 7 points (81% vs 74%). With 100 pairs (1 pair = 1%), this is an indication, not a proof.
- The **hybrid** rule (match only if both say match) did not beat the CNN on the hold-out (80% vs 81%). It misses fewer bugs (4 vs 8) but gives more false alarms (16 vs 11). Useful if missing a bug is worse than an extra check.
- **The two methods fail on different things** (test split):

![Missed bugs by CSS property](results/errors_by_property.png)

SSIM misses **corner radius** (a few corner pixels disappear in the average) and some **colours** (it is grayscale). The CNN misses more **font size, padding and font weight** changes (small shifts in size and spacing).

## 5. Problems we hit and how we solved them

| Problem | What we saw | Solution |
|---|---|---|
| Only one component at first | Could not split by component type | Added button, navbar, alert, form (later profile) with the same CSS variables |
| Random colours too close to the original | Labelled mismatch but looked the same | Minimum colour distance of 90 RGB units |
| Many match pairs were pixel-identical | Model could learn "identical = match" | Added tiny random changes to match pairs |
| Threshold picked on the data it was scored on | Optimistic baseline | Pick on train + validation, report on test |
| CNN collapsed to one class (50%) | Loss near 0, validation stuck | Froze BatchNorm layers; log `predicted_match` to catch it |
| Hybrid idea came from test errors | 99% on test not trustworthy | Made a new clean hold-out (`profile`); hybrid did not hold up |
| Same model code copied in 5 scripts | Risk of the copies drifting apart | One shared module, `scripts/uivision.py` |
| Big screenshots were cut off | Only the top-left 704×256 px was used | Larger images are now shrunk to fit the canvas |
| Answer was only "yes / no" | Developer still had to search for the bug | Difference map with red boxes |

## 6. What is new in this version

- **Where is the bug?** Difference map with red boxes in the dashboard, the API (`regions`, `overlay_png`) and `predict.py --save`.
- **Easier dashboard:** example buttons, one clear final answer, a warning when SSIM and CNN disagree, works offline.
- **One evaluation command:** `evaluate.py` writes all numbers to `results/metrics.json` and draws the three figures.
- **Stability check ready:** `multi_seed.py` trains with seeds 0, 1, 2 and reports mean ± spread.
- **Clean code:** shared `uivision.py`; `requirements.txt` filled in (it was empty); cache and lock files removed.
- **Large screenshots** are shrunk to fit instead of cut off.

An honest note on the difference map: it marks **every** changed pixel. A harmless 1-px padding shift moves all the content, so it also gets a box (on the training components, 105 of 150 match pairs had at least one box). That is why the map shows **where**, and the CNN decides **whether it matters**.

## 7. All commands

```powershell
# Re-create the dataset (deletes dataset/samples first; then adds the hold-out)
playwright install chromium
python scripts/generate.py
python scripts/generate_holdout.py

# Baseline
python scripts/baseline.py          # SSIM for every pair -> dataset/baseline_results.csv
python scripts/baseline_eval.py     # threshold from train + val, score on test

# CNN (internet needed once for ImageNet weights; 5–10 min on a CPU)
python scripts/train_cnn.py                     # -> models/best.pt
python scripts/multi_seed.py                    # seeds 0,1,2 -> mean ± spread

# Results and figures
python scripts/evaluate.py                      # -> results/
python scripts/list_errors.py                   # examples where the methods disagree
```

## 8. Repository structure

```
ui-vision/
├── components/              6 HTML components controlled by CSS variables
├── scripts/
│   ├── uivision.py              shared code: image loading, model, SSIM, difference map, compare()
│   ├── generate.py              5 main components (500 pairs)
│   ├── generate_holdout.py      clean hold-out component (profile)
│   ├── baseline.py, baseline_eval.py   SSIM baseline and threshold
│   ├── train_cnn.py             Siamese ResNet18 training (--seed, --out)
│   ├── multi_seed.py            train 3 seeds and summarise
│   ├── evaluate.py              all results + figures
│   ├── hybrid_eval.py, error_analysis.py, list_errors.py   earlier analysis scripts
│   ├── predict.py               compare one pair from the command line
│   └── api.py                   FastAPI
├── dashboard/               Next.js + Tailwind front end
├── dataset/                 labels.csv, baseline_results.csv, samples/ (1,200 images)
├── models/best.pt           trained CNN
├── results/                 metrics.json and figures
└── docs/screenshots/        dashboard screenshots
```

## 9. Limitations

- **Synthetic data.** Every bug is a CSS change on a simple component. Real differences are messier (fonts, anti-aliasing, layout shifts).
- **No real Figma exports yet.** The "design" is the component with its default CSS.
- **One colour theme**, five properties.
- **Small test sets.** 100 pairs per split; a few points of difference are not conclusive.
- **Single training run** so far; `multi_seed.py` is ready to measure the spread.
- **Component-sized inputs.** Big screenshots are shrunk, which can hide small bugs.
- **The difference map is not smart.** It shows every changed pixel, harmless or not.

## 10. Next steps

1. Run `multi_seed.py` and report mean ± spread.
2. Test on a real project: export a Figma frame and screenshot the real coded page.
3. More component types and colour themes; keep a clean hold-out untouched.
4. Tile large screenshots instead of shrinking them.
5. Name the type of bug (spacing, colour, typography), not only where it is.

## 11. Related work (brief)

Tools that compare a Figma design with an implemented page already exist (for example SmartUI, Design Diff and uimatch), and they mostly use pixel or structural comparison. This project does not claim a new comparison idea. Its contribution is a controlled study of **where SSIM fails on synthetic UI bugs** and **whether a small Siamese CNN, trained on generated pairs, handles those cases better on component types it has not seen**.
