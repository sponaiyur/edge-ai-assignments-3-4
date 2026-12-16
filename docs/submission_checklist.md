# Team 15 "Perceptron": submission checklist

**Deadline: Sunday 13 December 2026, 11:59 PM** (Google Form on Classroom).
Maintained by Member 2 (task_split.md §4 rule 4). State as audited on **2026-12-11** against commit `0e51815`.
Re-check anytime with: `python -B scripts/check_submission.py`

Status key: ✅ done · 🟡 partly done · ❌ not started / missing · ❓ unknown, owner to confirm

## 1. The three deliverables

| # | Deliverable | Owner | Status | What is still needed |
|---|---|---|---|---|
| D1 | **Video, 3–5 min**, Google Drive, "anyone with the link" | Member 2 coordinates; Member 4 runs the board; **every member speaks** | ❌ | Board running at least `ptq2` and `qat2`; `INFO` shown for each; `run_on_board.py` finishing. Needs the D3 board runs first. |
| D2 | **PDF report** (structure: `docs/report_skeleton.md`) | Member 2 assembles; section owners below | 🟡 | Q1–Q5 drafted in the notebook; Q6–Q13, 2 of 4 plots, Task 6–9 tables, TODO explanations, issues, LLM log and contributions all outstanding |
| D3 | **GitHub link** | Member 2 checks; file owners commit | 🟡 | See the file list below |

## 2. GitHub contents (D3)

| File | Owner | Status (2026-12-11) |
|---|---|---|
| `doorbell_gesture.ipynb` with outputs | M1 (Tasks 1–2), M3 (3–5), M4 (6–9) | 🟡 Tasks 1–5 have outputs. Task 6 save cell (cell 26) **never executed**; Tasks 6–9 cells have no outputs |
| `model_float.npz` | M1 | ✅ committed (sha256 `c5bd819d…7bca`) |
| `model_ptq8.npz`, `model_ptq2.npz`, `model_qat2.npz` | M3 | ❌ not in the repo |
| `results_float.json`, `results_ptq8.json`, `results_ptq2.json`, `results_qat2.json` (repo root; the notebook reads them from there) | M4 | ❌ none exist |
| `gestures.png` | M1 | ✅ |
| `ptq_vs_qat.png` | M3 | ✅ |
| `placement.png` | M4 (made by Task 7 cell) | ❌ |
| `verdict.png` | M4 (made by Task 9 cell) | ❌ |
| `doorbell_gesture/` sketch **exactly as uploaded** | M4 | ❌ `model.h` is still the **demo** model. Commit the `model.h` of the last model actually uploaded. |
| No stray `doorbell_gesture/build/` | everyone | ✅ none |

### Order that keeps the results honest (task_split.md §4: "do not combine results from different model versions")

1. **M3**: run the notebook top to bottom **once, on one machine**, through cell 26, so all four `.npz`
   come from one run. Commit the four `.npz` **and** the notebook from that same run.
   Cell 26 also rewrites `model_float.npz`; check its sha256 still starts with `c5bd819d`.
   *Why:* QAT is deterministic on one machine but **not across machines**. On the Member 2 laptop the
   notebook gives QAT 8-bit 0.950 / 2-bit 0.833, while the committed outputs show 0.958 / 0.825.
2. **M4**: for each of the four: `export_model.py` → upload → `INFO` → `run_on_board.py --team 15`.
   Keep `results_*.json` in the repo root. Commit the last uploaded `model.h`.
3. **M4**: re-run the notebook from the top (same machine as step 1) so Tasks 6–9 print tables and save
   `placement.png` and `verdict.png`. If the numbers in Tasks 3–5 change, the `.npz` are from another run: stop and go back to step 1.
4. **M2**: `python -B scripts/check_submission.py` must end with `0 fail`.

## 3. Q1–Q13 owner map (follows task_split.md §2–3)

| Q | Topic | Writer | Status |
|---|---|---|---|
| Q1 | Gestures in the plot; why accel is never zero | **Member 1** | 🟡 observations in notebook cell 5; reword for the report |
| Q2 | Scale and zero point | **Member 3** | 🟡 drafted in notebook |
| Q3 | Why int32 bias in `in_scale*w_scale` units | **Member 3** | 🟡 drafted in notebook |
| Q4 | Where PTQ broke | **Member 3** | 🟡 drafted in notebook |
| Q5 | Why QAT recovers; STE forward/backward | **Member 3** | 🟡 drafted in notebook |
| Q6 | Board vs `int_forward` with kernel c | **Member 4** | ❌ needs results |
| Q7 | Warm vs cold, cache size vs weight size | **Member 4**, co-write **Member 2** (suggested) | ❌ needs results. Fact to use: board build has a 32 KB data cache; int8 models are 41,048 B |
| Q8 | What fits in SRAM; 2 MB model | **Member 4**, co-write **Member 2** (suggested) | ❌ needs results |
| Q9 | simd vs c vs ansi speed | **Member 4** | ❌ needs results |
| Q10 | Why ESP-NN disagrees sometimes, more at 2-bit | **Member 4** | ❌ needs results |
| Q11 | Why ESP-NN can't run float | **Member 4**, co-write **Member 2** (suggested) | ❌ can be drafted now (no data needed) |
| Q12 | Packing 2-bit weights | **Member 4** | ❌ can be drafted now |
| Q13 | Which version to ship, placement, kernel | **Member 4** leads, all contribute | ❌ needs results |

## 4. Other report pieces

| Piece | Owner | Status |
|---|---|---|
| Five TODO functions explained line by line (TODO 1, 2a, 2b, 3, 4) | Member 3 (author), all must understand | ❌ |
| What broke and how it was fixed | everyone → Member 2 collects (`docs/setup_log.md` has M2's part) | 🟡 |
| LLM log (`docs/llm_log.md`) | everyone fills own rows → Member 2 | ❌ template only |
| Task 7/8 predictions recorded before results | Member 2 | ✅ `docs/task7_8_predictions.md` (2026-12-11 18:29 +0530, before any results existed) |
| Who did what (`docs/contributions.md`) | everyone fills own row → Member 2 | ❌ template only |
| Wokwi pre-validation notes | Member 2 | ✅ `wokwi/README.md` (compile-only; simulator run not done) |
