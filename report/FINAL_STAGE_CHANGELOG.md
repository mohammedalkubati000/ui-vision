# Final stage change log (2026-12-07)

Working copy only (base commit `b8c5aad`); nothing was committed or pushed. Backups of every edited file are in `backups_before_final_stage.zip` (delivered separately).

## Modified
* `README.md` - rewritten against the real files: status, results with duplicates and McNemar, error analysis, tracked dataset and weights, image sizes, evaluation commands, documentation index, limitations, licences.
* `DATA_STATEMENT.md` - fictional-name statement, real image sizes, shared design images in hold-out, access (data and weights tracked), licence/permission section, corrections note.
* `AI_USAGE.md` - Claude and ChatGPT with exact roles, student ran but did not write the scripts, review of all 27 cases, declaration with name and ID.
* `CONTRIBUTION_STATEMENT.md` - same facts; student work versus AI work.
* `ETHICS_AND_LIMITATIONS.md` - fictional character, AI tools, 13/13/1 review split, independence of the 27 cases.
* `review_gallery/REVIEW_LOG.md` - all 27 cases reviewed, process and roles stated, duplicate and similarity notes.
* `report/build_report.js`, `report/UI-Vision_Final_Report.docx`, `.pdf` - Section 11, AI Usage Log, contribution, limitations; 5 pages.
* `report/OFFICIAL_COMPLIANCE_AUDIT.md`, `report/REPORT_CHECKLIST.md` - refreshed.

## Created
* `report/build_presentation.js`, `report/UI-Vision_Presentation.pptx` (13 slides with speaker notes).
* `report/FINAL_STAGE_CHANGELOG.md` (this file).

## Not changed (verified)
`dataset/`, `models/best.pt` (md5 starts `6644df4e`), `results/` (byte-identical to the stage-4 archive; evaluation scripts re-run in a copy gave byte-identical outputs), application code (`scripts/`, `dashboard/`).

## Known inconsistency left on purpose
`results/ERROR_ANALYSIS.md` and `results/error_analysis_table.csv` still describe the cases as inspected by the AI only (they are under `results/`, which must not change). The student's review is recorded in `review_gallery/REVIEW_LOG.md`.
