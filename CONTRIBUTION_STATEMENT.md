# Contribution Statement - UI-Vision (COMP 491)

## 1. Project type and responsibility

UI-Vision is an **individual project**. According to the student, there are no other team members; the student is the only person responsible for the project and for submitting it.

| Field | Value |
|---|---|
| Student | Mohammed Alkubati |
| Student ID | 221120353 |
| Course | COMP 491 / INFO 491 / HIS 491 Computer Vision - instructor Dr. Mohammed Al Gabri |
| Role | Project owner; responsible for the submitted work, the report and the live demo |

## 2. Student's work versus AI assistance

AI assistance is documented in full in `AI_USAGE.md`. The table below separates what the **student** did from what the **AI assistants (Claude and ChatGPT)** did. Only Claude and ChatGPT were used, according to the student. Tasks done by the AI alone are not credited to the student. Where the history does not say, the field is marked `[CONFIRM]` for the student to complete.

| Task | Student | AI assistant |
|---|---|---|
| Project idea and proposal text | Pasted the proposal text into the chat. Origin of that text: `[CONFIRM: written by me / provided by the instructor / other]` | Turned it into a Word proposal and gave an opinion |
| Contact with the instructor | `[CONFIRM: what was actually sent, and when]` | Drafted message versions |
| Dataset design and generator, HTML components | Ran the generation scripts on his own computer and kept the outputs. Did not write the scripts | Designed the approach and wrote the code |
| SSIM baseline, Siamese ResNet18, hybrid rule, inference script, API, dashboard | Saved the files, ran every command locally, pasted outputs and screenshots, decided what to continue or postpone | Wrote the code and instructions; interpreted the outputs; fixed failures |
| Hold-out component (`profile`) | Ran the generation | Wrote `generate_holdout.py`; added after the test split was found to be contaminated |
| Scope decisions (not claiming the hybrid's test score, postponing the public link and real-project tests, requesting an audit, approving each fix stage) | Made these decisions | Gave options and recommendations |
| GitHub repository | Ran the git commands, including removing the nested `dashboard/.git`, and pushed | Suggested the commands and README text |
| Requirement audit and fix stages 1-5 | Instructed and approved each stage. Copying the delivered files into the real project and running `git rm --cached` are the student's steps: `[CONFIRM: done / not yet]` | Performed the work in a sandbox copy of the repository and checked it there |
| Visual inspection of the 27 error cases | Reviewed all 27 (E01-E27) **together with ChatGPT** and approved the note for each case on 2026-12-07 (`review_gallery/REVIEW_LOG.md`). For E11-E27 the review used Claude's text reports because images could not be uploaded to ChatGPT. Did not inspect the images alone | Claude made the first inspection of all 27 and wrote the text reports for E11-E27; ChatGPT helped the student review and recorded the notes for E06-E10 (the notes for E11-E27 were given by the student after the review with ChatGPT) |
| Reviewing the project and results, writing prompts | Used ChatGPT for this, according to the student (2026-12-07) | Claude received the prompts and did the work |
| Final report | `[CONFIRM: reviewed and takes responsibility - date]` | Drafted the text from the result files |
| Live demonstration | `[CONFIRM: presented by the student]` | None |

According to the student (2026-12-07), he ran the commands and scripts but did **not** write the Python scripts himself; Claude wrote them. The student's contribution is the idea and scope, running and testing, decisions, the error-case review with ChatGPT, and responsibility for the submission.

## 3. Declaration

I, Mohammed Alkubati (ID 221120353), am the only student and the sole owner of this project. Signature (typed, as given by the student): Mohammed Alkubati. Date: `[STUDENT TO ADD]`. `[STUDENT TO CONFIRM: that every statement above is accurate]` No other signatures are required.
