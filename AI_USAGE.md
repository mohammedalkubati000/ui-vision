# AI Usage Log - UI-Vision (COMP 491 Computer Vision project)

This file documents how AI tools were used in this project. It is written from the actual conversation and repository history only. Where the history does not show something (exact dates, who sent a message, other tools), it is left as a placeholder marked `[AUTHOR TO COMPLETE: ...]` instead of being guessed. Nothing below is a reconstructed prompt: the full chat transcripts are the primary record.

## 1. Summary (plain statement)

The project was built with **heavy AI assistance**. According to the conversation history, the AI assistant wrote the code in `scripts/`, the HTML components, the dashboard, the README and the Word report drafts; the author saved and ran them on their own computer, shared the terminal output and screenshots, and made scope decisions (for example: postponing the public link, requesting a clean hold-out component, asking for an audit). The project's evaluation results are therefore results of AI-written code that was executed by the author, not of code the author wrote from scratch.

According to the student (2026-12-07): he executed commands and ran the scripts, but he did **not** write any Python script himself; Claude wrote them. Nothing in this project's code is credited to the student as written by him.

## 2. Tools

| Tool | Used for | Model / version |
|---|---|---|
| Claude (Anthropic), chat on claude.ai with a code sandbox, web search and file tools | Wrote the code, scripts, HTML components, dashboard, README and report drafts; produced the documents and the figures; made the first inspection of the error cases and wrote the text reports of E11-E27 (items in section 3) | Earlier sessions: `[AUTHOR TO COMPLETE: not recorded in the history available here]`. Fix-and-verify phase of 2026-12-07: Claude Sonnet 5.5 |
| ChatGPT (OpenAI) | According to the student (2026-12-07): helped review the project and its results, helped write the prompts, and helped the student review the error cases E01-E27 (ChatGPT recorded the notes for E06-E10; the notes for E11-E27 were given by the student after the review with ChatGPT; the student approved all of them). It did not write the project's code | `[STUDENT TO COMPLETE: model/version, not recorded]` |

Only these two AI tools were used, according to the information available (the student's statement of 2026-12-07). No other AI tool is recorded.

Non-AI components that are not "AI assistance" but must be credited: Playwright/Chromium (rendering), OpenCV and scikit-image (SSIM), PyTorch/torchvision with **ImageNet-pretrained ResNet18 weights** (third-party pretrained model), FastAPI, Next.js, Tailwind CSS, Git/GitHub.

## 3. What AI did, what the author did, what was checked

The student's own role, as he stated it on 2026-12-07: he ran the commands and scripts, supplied the project idea and made the decisions, reviewed the error cases with ChatGPT, and approved the notes. He did not write the scripts.

"Checked by AI" means checked by the assistant inside its own sandbox. It is **not** independent human verification.

| # | When | Task | AI contribution | Author action visible in the chat | Evidence | Checked by |
|---|---|---|---|---|---|---|
| 1 | Nov 2026 | Proposal document | Produced a Word proposal from the proposal text the author pasted, and gave an opinion on it. Later added Evaluation, CNN justification, Related Work, Limitations and 3 dashboard figures | Pasted the proposal text; asked for changes. Origin of the original proposal text: `[AUTHOR TO COMPLETE: written by you / given by the instructor / other]` | `UI-Vision_Project_1.docx` (`[AUTHOR TO COMPLETE: confirm this is the AI-generated file as you edited it]`) | Not independently checked |
| 2 | Nov 2026 | Messages to the instructor | Drafted Arabic, English and short versions asking whether the idea was approved | Supplied their own Arabic draft; whether and when anything was sent is not recorded: `[AUTHOR TO COMPLETE]` | Chat only | - |
| 3 | Nov 2026 | Feasibility questions (is the idea already implemented, SEO checks, time estimate) | Answered, with web search | Asked the questions | Chat only | Claims about prior work were **not** verified by the author; check them against real sources before they are cited in the report |
| 4 | Nov 2026 (progress logged Nov 22-23) | Build: environment, synthetic dataset generator, SSIM baseline, Siamese ResNet18, hybrid rule, `predict.py`, FastAPI, Next.js dashboard | Wrote the code and the step-by-step instructions; interpreted the outputs the author pasted; changed the code when runs failed (e.g. first CNN run predicted one class only, fixed by freezing BatchNorm) | Created folders and files, ran every command in their own Windows/PowerShell/VS Code setup, pasted outputs and screenshots, chose to continue or postpone steps | `scripts/`, `components/`, `dashboard/`, terminal output pasted in the chat | The author's pasted output shows the pipeline running on their machine. The assistant did not re-run that phase at the time |
| 5 | Nov 2026 (commit `b8c5aad`, 2026-11-23) | GitHub upload and README | Drafted the README and the git commands, diagnosed the embedded `dashboard/.git` problem | Ran the git commands, deleted `dashboard/.git`, pushed | Repository history | Later audit found errors (see section 4) |
| 6 | Nov 2026 | Hold-out component | After error analysis had been run on the test split, the assistant added a clean hold-out component (`profile`) | `dataset/labels.csv` contains the `profile` rows, so the generation script was run on the author's machine | `scripts/generate_holdout.py`, `dataset/labels.csv` | Recomputed in the audit |
| 7 | about 2026-12-06 | Read-only audit against the 22-item requirement list | Cloned the repo to a scratch folder, recomputed SSIM, hashed files, produced a compliance table and a rough readiness estimate (about 48%, about 9-11 of 20 under an assumed equal-weight mapping) | Wrote the audit instructions and constraints. The instructor's official requirement document was **not** provided, so the checklist is the author's | Chat | Estimate is not a grade prediction |
| 8 | 2026-12-07 | Fix stages 1-4 | Added the `profile` hold-out to `train_cnn.py`; wrote `requirements.txt`, `.gitignore`, `scripts/evaluate.py`, `scripts/list_errors.py`, `scripts/error_gallery.py`, `scripts/error_stats.py`; generated `results/`; inspected all 27 error cases visually (section 5); wrote `results/ERROR_ANALYSIS.md` | Authorised each stage, asked for the files; copying them into the real project and running `git rm --cached` were left to the author | `results/`, `scripts/` | Checked by AI in a sandbox copy (section 5). The student reviewed all 27 cases with ChatGPT, using Claude's reports (section 5). Author re-run: `[ ] pending` |
| 9 | 2026-12-07 | Stage 5 documents | Wrote this file, `CONTRIBUTION_STATEMENT.md` and `ETHICS_AND_LIMITATIONS.md` | Asked for them | These files | Checked for placeholders and unsupported claims only |

## 4. Mistakes made by the AI during the project (recorded for honesty)

* Empty `.gitignore` and `requirements.txt` were created and pushed; this was missed until the audit.
* A commit message said the training script's split mapping was updated, but only `baseline_eval.py` had changed; `train_cnn.py` raised `KeyError: 'profile'`.
* The first CNN training collapsed to one class (50% accuracy).
* One early hypothesis (that image down-scaling hid corner-radius changes) was wrong.
* Error analysis was first done on the test split, which reduced how clean the test numbers are.
* A "1 pair = 1%" statement was made without checking for duplicate pairs. Duplicates exist (only 63 / 57 / 63 distinct image pairs per 100 rows in validation / test / hold-out).
* A "69% on 200 pairs" figure in an early version came from data that was later regenerated and cannot be reproduced; the current data gives 68% on 100 pairs.

## 5. What has and has not been verified

**Checked by the AI in a sandbox copy** (GitHub commit `b8c5aad` plus the changes of stages 1-4, Python 3.13, CPU, torch 2.15.0):

* Dataset: 600 pairs, 1,200 images present, no component shared between splits.
* SSIM values recomputed from the PNG files match `dataset/baseline_results.csv` exactly; the 0.921 threshold is re-derived from train+val only.
* `models/best.pt` loads, and the CNN probabilities recomputed with an independent loader agree to about 3e-6.
* Accuracy, precision, recall, F1 and confusion counts for 3 models x 3 splits match scikit-learn.
* A 1-epoch smoke run of the real training script ran end to end (random weights, because the pretrained-weight download is blocked in the sandbox, so its accuracy is meaningless).
* `pip install -r requirements.txt` in a fresh virtual environment succeeds and `pip check` reports no conflicts.
* The evaluation scripts give identical files on repeated runs.
* Every numerical claim in `results/ERROR_ANALYSIS.md` was re-derived from the raw result files.

**Not verified (do not claim these):**

* A full 8-epoch training run with ImageNet weights after the stage-1 change (not run; it would also overwrite `models/best.pt`).
* A clean install and run on the author's own computer (Windows, Python 3.14); the `fastapi` / `uvicorn` / `python-multipart` pins are the latest versions available in the sandbox, not necessarily the author's.
* Behaviour on real Figma exports or real websites, and any online deployment.
* Whether the generated labels agree with human judgement.
* That the student inspected the original images unaided. His review of the 27 cases was done with ChatGPT and, for E11-E27, from Claude's text reports (see below).

**Visual inspection of error cases.** All 27 error cases (25 distinct images) were first inspected **by the AI assistant (Claude)** (`results/error_gallery_1..4.png`; the earlier description is in `results/ERROR_ANALYSIS.md`, which was not edited). The error cases were reviewed on 2026-12-07 in five groups (E01-E05, E06-E10, E11-E15, E16-E20, E21-E27). Claude made the first inspection of all 27 cases. The student then reviewed them together with ChatGPT and approved the note for each case in the chat (`review_gallery/REVIEW_LOG.md`). For E11-E27 the images could not be uploaded to ChatGPT, so Claude wrote detailed text reports from the original images (with pixel measurements) and the student reviewed these with ChatGPT. The student did not inspect the images alone: Claude and ChatGPT both took part. The student's approval date is 2026-12-07 (confirmed in the chat). He approved the 27 notes in `review_gallery/REVIEW_LOG.md`; that file is the record of his review, and it is coarser than the AI's case table.

- [x] Author reviewed all 27 cases (E01-E27) with ChatGPT, from the review sheets and, for E11-E27, from Claude's text reports, and approved the notes in `review_gallery/REVIEW_LOG.md` (2026-12-07, confirmed in chat).
- [ ] Author inspected the original images unaided (without Claude's reports or ChatGPT). `[STUDENT TO CONFIRM if applicable]`

The review also found that the 27 cases are **not 27 independent visual examples**: all 15 hold-out cases (E13-E27) share one DESIGN image; E22 and E23 have byte-identical CODE images; E08 and E09 render identically; E21 and E26 are similar; E25 is nearly identical to E19 and E20.

## 6. Declaration

Student: **Mohammed Alkubati**, student ID **221120353**. Signature (typed, as given by the student): Mohammed Alkubati. Date: `[STUDENT TO ADD]`. `[STUDENT TO CONFIRM: that this log is accurate]` UI-Vision is an individual project; no other signatures are needed.
