# Dashboard wording — recommendation for the Dashboard stage (NOT applied)

No file was changed in this stage. Current wording appears at:

| File | Line | Current text | Proposed text |
|---|---|---|---|
| `dashboard/app/page.tsx` | 22 | `"High Match (Production Ready)"` / `"Visual Mismatch (Needs Fix)"` | `"High Similarity — Human Review Required"` / `"Visual Mismatch — Review Required"` |
| `README.md` | 16 | `**High Match** (production ready)` | `**High Match** (high similarity; a human should still review it)` |
| `README.md` | 163 | example uses "High Match, bug missed" | keep the example; only check the wording is consistent |
| `ETHICS_AND_LIMITATIONS.md` | 55 | describes the current "Production Ready" wording as a risk | rewrite in the past tense after the change |

**Do not change** `scripts/api.py` lines 48 and 50 (`"High Match"` / `"Visual Mismatch"`). `dashboard/app/page.tsx` line 15 tests `text === "High Match"`; renaming the API strings would break that check. Change only the display label, and add a one-line note under the verdict such as "Triage aid, not a replacement for human visual QA".

Reason: hold-out results (CNN missed 8/50 bugs; SSIM 19/50) do not support a "Production Ready" claim.
After the change, re-run the dashboard against one real pair and record the result (Stage 8).
