# Data Statement — UI-Vision

Every figure below was checked against the files in this working copy (`dataset/`, `scripts/`, `components/`, `results/`). Items that could not be verified are marked.

## 1. Purpose
The dataset trains and evaluates two classifiers that compare a **design image** with a **code image** of the same UI component and decide whether the code matches the design (`match`) or contains a visible difference (`mismatch`). It was built for the COMP 491 course project and is not a general benchmark.

## 2. Nature of the data
- **Fully synthetic.** No photographs, real websites, real Figma files, scraped content or user data. Every image is a Chromium screenshot (Playwright, `scripts/generate.py`, `scripts/generate_holdout.py`) of one of six small HTML components in `components/`.
- The components are card, button, navbar, alert, form and profile. Each is driven by five CSS variables: padding, background colour, font weight, border radius and font size (defaults: 24 px, #2563eb, 600, 12 px, 16 px).
- The profile component displays the text "Sara Ahmed / Product Designer" (`components/profile.html`). According to the student (2026-12-07), this is a **fictional** character, not a real person.
- The data do not represent real websites or real users.

## 3. Size
| Item | Count | How verified |
|---|---|---|
| Labelled pairs | 600 | rows in `dataset/labels.csv` |
| PNG images | 1,200 (600 design + 600 code) | files in `dataset/samples/` |
| Pairs per component | 100 (50 match, 50 mismatch) for each of the six components | `labels.csv` |
| Design images per component | **1** (all 100 design images of a component are byte-identical) | md5 of the design files |
| Image size | varies by component and by change: all 1,200 PNGs are between 97 and 696 px wide and between 28 and 218 px high (124 distinct sizes, measured with Pillow). The CNN pastes each image at the top-left of a fixed 704×256 canvas and scales it by 0.5 | measured on every file |

Other files in `dataset/`: `labels.csv` and `baseline_results.csv` (SSIM scores); `test_original.png` is an extra capture and is not part of the 600 pairs.

## 4. Organisation and labels
- File names: `<component>_<NNNN>_design.png` and `<component>_<NNNN>_code.png`; `labels.csv` columns are `id, component, label, change`.
- **Who labelled:** nobody. Labels are produced by the generator. The `change` column records the CSS variables that were changed.
- **Rule:** a `match` pair applies only tiny perturbations (about ±1 px padding or radius, ±3 per RGB channel of the background, ±0.5 px font size, each at random; some pairs are identical). A `mismatch` pair applies one or two visible changes (padding 6–48 px, a background at least 90 RGB units from the base blue, font weight 300/400/800/900, radius 0–40 px, font size 11–24 px).
- The labels are therefore **generated, not human judgements**. Whether people agree with them was not tested.

## 5. Split
The split is by component, so each evaluation split contains a component never seen in training.

| Split | Component(s) | Pairs |
|---|---|---|
| Train | card, button, navbar | 300 |
| Validation | alert | 100 |
| Test | form | 100 |
| Hold-out | profile | 100 |

Seeds: 42 (`generate.py`, five components), 123 (`generate_holdout.py`, profile), 0 (`train_cnn.py`). The hold-out component was generated after the first round of results, but the error analysis and the hybrid rule were built on the test split, so **the test split is contaminated** and the validation split was used to choose the best training epoch. The hold-out is the cleanest split but it is a single component.

## 6. Known limitations
- Small: 600 pairs, six components, **one design image per component**.
- **Design images:** all 15 hold-out error cases E13-E27 share the one profile design image, so they are not independent examples (also E22 and E23 have byte-identical code images).
- **Duplicates:** the rendering depends only on the CSS values, so many pairs are pixel-identical. Distinct rendered pairs per 100 rows: validation 63, test 57, hold-out 63 (`results/error_stats.json`). One pair is therefore not 1% of independent evidence. Weights 800 and 900 (alert, form) and 300 and 400 (profile) render identically.
- Synthetic labels and one visual style (blue rounded boxes); no real-world typography, layouts, colours or screenshots. Nothing here shows the models work on real designs.
- Small differences (about 1 px) are labelled `match` by rule, and some people would judge them differently.

## 7. Privacy and responsible use
No personal data or third-party content is included; no permission was needed for the images. This statement makes no licence claim for the data beyond the project itself: **no data licence file exists in the repository** `[AUTHOR TO COMPLETE: choose and state a licence if the data are shared]`. The data are for the course project and for research on this method only, and should not be used to validate real products.

## 8. Access and regeneration
- The images and `labels.csv` are **inside the repository** under `dataset/` (the Git index lists 1,203 files there: 1,200 sample PNGs, `labels.csv`, `baseline_results.csv`, `test_original.png`). The trained weights `models/best.pt` are also tracked. Access: clone the repository, or regenerate as below.
- To regenerate: `python -m playwright install chromium`, then `python scripts/generate.py`, then `python scripts/generate_holdout.py` (see `README.md`, section 9). **Warning:** `generate.py` deletes `dataset/samples/` before it starts, and `generate_holdout.py` refuses to run if profile rows already exist.
- Regeneration from the seeds on another machine was **not** verified; the browser version may change pixel output.

## 9. Licence and permission
Nothing in the project history documents a licence or a permission for the images. They were generated by the project's own scripts from its own HTML components, so no third-party permission is needed for them, but **no data licence is documented** and none is claimed here. `[AUTHOR TO COMPLETE: choose and state a licence if the data are shared]`. The ImageNet-pretrained weights used by the CNN are a separate third-party resource (see `ETHICS_AND_LIMITATIONS.md`); their licence was not verified.

## 10. Corrections made on 2026-12-07
`README.md` was brought into line with this statement: it no longer says that the dataset and the weights are "not committed" (they are tracked), no longer says "1 pair = 1%", and states the real image sizes.
