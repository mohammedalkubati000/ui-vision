# Error gallery review log

Status is `Reviewed by student` only where the student has confirmed it. The error cases were reviewed on 2026-12-07 in five groups (E01-E05, E06-E10, E11-E15, E16-E20, E21-E27). Claude made the first inspection of all 27 cases. The student then reviewed them together with ChatGPT and approved the note for each case in the chat (the notes are in this log). ChatGPT recorded the notes for E06-E10; the notes for E11-E27 were given by the student after the review with ChatGPT. For E11-E27 the images could not be uploaded to ChatGPT, so Claude wrote detailed text reports from the original images (with pixel measurements) and the student reviewed these with ChatGPT. The student did not inspect the images alone: Claude and ChatGPT both took part. Counts from the student's notes: 13 cases clear or very clear, 13 subtle or very slight, and 1 (E23) a byte-identical duplicate of a clear case (E22). `results/ERROR_ANALYSIS.md` and `results/error_analysis_table.csv` are the earlier AI-only descriptions; they were not edited.

| Case | Split | Error type | Generated change | Status | Student-confirmed note |
|---|---|---|---|---|---|
| E01 | val (alert) | missed_bug | weight=400 | Reviewed by student | Subtle difference in font weight. |
| E02 | val (alert) | missed_bug | font-size=20px | Reviewed by student | Clear difference in font size, with text wrapping. |
| E03 | test (form) | missed_bug | font-size=20px | Reviewed by student | Clear difference in heading size. |
| E04 | test (form) | missed_bug | weight=300 | Reviewed by student | Subtle difference in font weight. |
| E05 | test (form) | missed_bug | pad=48px, font-size=20px | Reviewed by student | Very clear difference in spacing and font size. |
| E06 | test (form) | missed_bug | weight=900, pad=48px | Reviewed by student | Very clear difference in card size, spacing and heading weight. |
| E07 | test (form) | missed_bug | pad=12px, radius=0px | Reviewed by student | Very clear difference in card size, spacing and corners. |
| E08 | test (form) | missed_bug | weight=900 | Reviewed by student | Subtle difference in font weight. |
| E09 | test (form) | missed_bug | weight=800 | Reviewed by student | Subtle difference in font weight; visible output identical to E08. |
| E10 | test (form) | missed_bug | font-size=22px | Reviewed by student | Clear difference in heading size. |
| E11 | test (form) | missed_bug | pad=8px, font-size=22px | Reviewed by student | Clear visual differences (smaller padding and larger label text). DESIGN image is identical to E12's. |
| E12 | test (form) | missed_bug | pad=6px | Reviewed by student | Clear visual differences (smaller padding). DESIGN image is identical to E11's. |
| E13 | holdout (profile) | false_alarm | pad=23px, bg=#2664ec, radius=11px | Reviewed by student | Very slight difference, mostly not noticeable by eye. DESIGN image is identical to E14 and E15; CODE output is nearly identical to E15. |
| E14 | holdout (profile) | false_alarm | pad=23px, bg=#2361ee, font-size=16.5px | Reviewed by student | Very slight difference, mostly not noticeable by eye. DESIGN image is identical to E13 and E15. |
| E15 | holdout (profile) | false_alarm | pad=23px, bg=#2364ee, radius=13px | Reviewed by student | Very slight difference, mostly not noticeable by eye. DESIGN image is identical to E13 and E14; CODE output is nearly identical to E13. |
| E16 | holdout (profile) | false_alarm | pad=23px | Reviewed by student | Very slight difference, hardly noticeable. |
| E17 | holdout (profile) | false_alarm | pad=23px, bg=#2862ed, radius=13px | Reviewed by student | Very slight difference, not noticeable by eye. |
| E18 | holdout (profile) | false_alarm | pad=23px, bg=#2361e8, radius=11px, font-size=15.5px | Reviewed by student | Minor difference in text width, visible on direct comparison. |
| E19 | holdout (profile) | false_alarm | pad=25px, radius=13px | Reviewed by student | Very slight difference in card size. |
| E20 | holdout (profile) | false_alarm | pad=25px, bg=#2264e8 | Reviewed by student | Very slight difference in card size and colour. |
| E21 | holdout (profile) | missed_bug | weight=400, font-size=20px | Reviewed by student | Very clear difference in text size and name weight. CODE is similar to E26 (they differ mainly in name weight). |
| E22 | holdout (profile) | missed_bug | weight=400 | Reviewed by student | Clear difference in name weight. CODE output is byte-identical to E23. |
| E23 | holdout (profile) | missed_bug | weight=300 | Reviewed by student | CODE output is byte-identical to E22, so it is not an independent visual example. |
| E24 | holdout (profile) | missed_bug | weight=900 | Reviewed by student | Very clear difference in name weight. |
| E25 | holdout (profile) | false_alarm | pad=25px | Reviewed by student | Very slight difference, hardly noticeable. CODE is nearly identical to E19 and E20. |
| E26 | holdout (profile) | missed_bug | font-size=20px | Reviewed by student | Very clear difference in text size. CODE is similar to E21 (they differ mainly in name weight). |
| E27 | holdout (profile) | missed_bug | font-size=12px | Reviewed by student | Very clear difference: text made smaller. |

Reviewed: 27 of 27 (E01-E27, groups 1 to 5). Not reviewed: 0. Note: the student's review covers the error cases only; it does not change any result, metric, dataset, label or model weight.
