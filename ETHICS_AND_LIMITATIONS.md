# Ethics & Limitations - UI-Vision

UI-Vision compares a design image with a screenshot of the coded page and returns *High Match* or *Visual Mismatch*. This section states what the project does and does not show. **The results are not proven, and nothing here supports using the model outside the data it was evaluated on.**

## 1. Data source and permission

* All 600 image pairs are **synthetic**: six small HTML components (`components/`: card, button, navbar, alert, form, profile) rendered with Chromium (Playwright) after changing five CSS variables (padding, background colour, font weight, corner radius, font size). Scripts: `scripts/generate.py` (seed 42) and `scripts/generate_holdout.py` (seed 123).
* No external dataset, website, user content or scraped material is used, so there is no third-party content to obtain permission for.
* The only personal-looking text is the name "Sara Ahmed / Product Designer" in the profile component. According to the student (2026-12-07), it is a **fictional** character in the project data, not a real person.
* The CNN starts from **ImageNet-pretrained ResNet18 weights** (torchvision). Two different things must not be mixed up: (a) ImageNet's terms of access cover access to the ImageNet data (non-commercial research and educational use, per image-net.org/download); (b) the licence or terms of the torchvision weights file is a separate matter and **was not verified** (the torchvision page could not be fetched). `[AUTHOR TO COMPLETE: check the licence of the exact weights file before any use beyond the course.]`

## 2. Privacy

* The training and evaluation data contain no personal data.
* If the tool is applied to real projects, the designs and screenshots may contain confidential business material or personal data (names, emails, customer data). Do not upload such material to a shared or public deployment.
* As written, `scripts/api.py` keeps uploaded images in memory only (it does not save them) and its CORS setting allows only `http://localhost:3000` (this restricts browsers, not other clients). It has **no authentication and no file-size limit**, and it has not been security-tested. It must not be exposed to the internet as it is.
* A public demo link was discussed but postponed; none exists as far as the project history shows. If one is created later, uploaded images would be processed by the hosting provider, and this section must be updated.

## 3. Limits of the data and the designs

* **Only three designs matter for evaluation.** There is exactly one design image per component, so validation, test and hold-out each test a single layout (alert, form, profile).
* **The 27 error cases are not 27 independent examples.** The review found that all 15 hold-out cases (E13-E27) use one DESIGN image, E22 and E23 are byte-identical, E08 and E09 render identically, E21 and E26 are similar and E25 is almost identical to E19 and E20.
* **Small and repetitive.** 100 pairs per evaluation split, but only **63 / 57 / 63 distinct image pairs** (validation / test / hold-out): identical settings render identical images. Duplicate-adjusted CNN accuracy is 0.968 / 0.842 / 0.778 against raw 0.97 / 0.84 / 0.81.
* **Narrow variation.** Only five CSS variables change. Nothing else that real pages differ in is covered: images, shadows, gradients, icons, responsive layouts, dark mode, different browsers or operating-system font rendering, animations, or real Figma exports.
* **Single language and direction.** All text is English, left-to-right. Arabic or other right-to-left layouts were not tested.
* **Same renderer on both sides.** Design and code images come from the same rendering pipeline, which is unlike a Figma export compared with a real browser screenshot.
* In the evaluated components, weights 800 and 900 (alert, form) and 300 and 400 (profile) render pixel-identically (`results/identical_renders.csv`), so some "different" settings are the same image.

## 4. Labels are generated, not human judgements

* A pair is "match" or "mismatch" because of **how the generator built it** (tiny perturbations such as a 1 px padding shift are "match"; visible changes are "mismatch"), not because a person judged it.
* After the review of all 27 error cases (2026-12-07), 13 of them were judged **subtle or very slight** by the student and 13 clear or very clear (one more is a byte-identical duplicate of a clear case). Some "mismatch" labels are visually subtle (a few hundred pixels differ, e.g. a lighter font weight) and some "match" labels are 1 px shifts. A human reviewer could disagree with either. Agreement between these labels and human judgement was **not measured**.

## 5. Reliability of the reported numbers

* **Validation is optimistic**: the best training epoch was chosen on it.
* **Test (form) is contaminated**: its errors were analysed before the hold-out existed, and the hybrid rule was designed after seeing them. Treat test numbers as illustrative.
* **Hold-out (profile) is the cleanest split** (no decision was based on it), but it is one component and about 63 distinct pairs.
* **The CNN is not shown to be better than the SSIM baseline on clean data.** On the hold-out: CNN 0.81 (95% interval 0.72-0.87) against SSIM 0.74 (0.65-0.82); a paired McNemar test gives p = 0.30 (p = 0.70 on test; p = 0.0002 on validation, which chose the epoch). Counting duplicates as independent makes these p-values optimistic.
* Results come from a single trained model and a single run. No repeated seeds, no cross-validation, and the full training script was not re-run after the stage-1 fix (see `AI_USAGE.md`).
* The hybrid rule (match only if SSIM and CNN agree) is exploratory and is not claimed as an improvement: 0.99 on the contaminated test, 0.80 on the hold-out.

## 6. Errors the tool makes, and what they cost

On the hold-out (50 true mismatches and 50 true matches), `results/metrics.csv`:

| Model | Missed bugs (real mismatch called match) | False alarms (real match called mismatch) |
|---|---|---|
| SSIM baseline | 19 of 50 (38%) | 7 of 50 (14%) |
| CNN (final model) | 8 of 50 (16%) | 11 of 50 (22%) |

On the test split the CNN missed 16 of 50 and raised no false alarm; on validation it missed 3 of 50. The numbers describe this synthetic data only.

* **Missed bug (false "High Match"):** a visible design deviation can ship unnoticed. In the error analysis the CNN most often missed font-weight changes, a 20 px font-size change, and some large padding changes, often with high confidence (see `results/ERROR_ANALYSIS.md`).
* **False alarm (false "Visual Mismatch"):** wasted review time, and over time people may stop trusting the tool. On the hold-out, matches carrying a ±1 px padding perturbation (alone or with other tiny perturbations) were flagged in 11 of 15 cases.
* **Wording risk:** the dashboard currently shows "High Match (Production Ready)". The results do not support a "production ready" claim: the model only compares two images and cannot judge function, accessibility, content or behaviour. `[AUTHOR TO DECIDE: change the dashboard wording, e.g. to "High similarity - still needs human review". Not changed in this stage.]`
* **Automation bias:** a confident score invites people to skip the review. The CNN was often very confident when it was wrong (mean p(match) 0.87 on its missed bugs).

## 7. Fairness limits

No human subjects or personal attributes are involved, so demographic fairness was not evaluated and no claim about it is made. The relevant limits are coverage limits: English-only left-to-right text, one visual style per component, no accessibility checks (contrast, focus states, screen readers), and thresholds fitted to three designs. The tool may work worse on design styles, languages and layouts that differ from these, and a "High Match" says nothing about accessibility or inclusive design.

## 8. Intended use

UI-Vision is a **triage aid** for a human reviewer, not a replacement for visual QA. Any "High Match" should still be checked by a person, and every "Visual Mismatch" is a prompt to look, not a verdict. The project was built and evaluated as a course exercise; it is not validated for production use and must not be described as such.

## 9. AI assistance

Two AI tools were used, according to the student: Claude wrote the code, scripts and document drafts, and ChatGPT helped review the project and results, write prompts and review the error cases. The student ran the scripts but did not write them. See `AI_USAGE.md` for details, what was checked, and what was not.
