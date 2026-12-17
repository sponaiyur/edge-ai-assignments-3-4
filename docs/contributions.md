# Who did what: Team 15 (TEMPLATE: each member writes their own row)

README §4.2 asks for "who did what". Planned ownership is in `docs/task_split.md` §2. This table is for
what each person **actually** did. Nothing here has been filled in on anyone's behalf.

| Member | Name | Planned role (task_split.md) | What I actually did | Commits / files | Video part (what I explain) |
|---|---|---|---|---|---|
| 1 | Anushka Sharan | Data and baseline (Tasks 1–2) | Gesture plot; float baseline (accuracy 0.933, 40,742 params); `TEAM = 15` setup. Also covered Member 2 (next row). Also generated `model_ptq8.npz`, `model_ptq2.npz` and `model_qat2.npz` on my laptop. | Commit 64ee8dc: `gestures.png`, `model_float.npz`, notebook Tasks 1–2. Commit 0124b77: `model_ptq8.npz`, `model_ptq2.npz`, `model_qat2.npz` and notebook outputs through Task 6 save | [[ ]] |
| 2 | Anushka Sharan (Member 1, covering this role) | Validation and coordination (supports 6–9, report, submission) | Submission checker; report skeleton; submission checklist; setup log; Wokwi compile pre-validation and Wokwi smoke test (passed 2026-12-17); Task 7/8 LLM predictions recorded before any board results and scored against `results_*.json`; LLM log and contributions templates. | Commits fe812f3, c97e984, 6251ad7: `scripts/check_submission.py`, `docs/submission_checklist.md`, `docs/report_skeleton.md`, `docs/setup_log.md`, `docs/task7_8_predictions.md`, `docs/llm_log.md`, `docs/contributions.md`, `wokwi/` | [[ ]] |
| 3 | Shraddha | Quantisation and models (Tasks 3–5) | Implemented symmetric per-tensor weight quantisation, activation calibration, int32 bias quantisation and integer-only inference. Validated 8-bit PTQ against the float baseline; evaluated PTQ at 8, 6, 4, 3 and 2 bits; implemented fake quantisation using STE and performed QAT. Generated the PTQ-versus-QAT comparison plot and exported the deployment models. | Commit `0e51815` — `doorbell_gesture.ipynb`, `ptq_vs_qat.png`. Model artefacts: `model_ptq8.npz`, `model_ptq2.npz`, `model_qat2.npz`.  | Explain the quantisation pipeline, how scales and int32 biases are used in integer inference, the difference between PTQ and QAT, and the effect of reducing weight precision on accuracy. |
| 4 | [[ask teammate]] | Board deployment and hardware analysis (Tasks 6–9) | [[ ]] | [[ ]] | [[ ]] |

Notes for whoever fills this in:
- If one person covered more than one role, say so in that person's row. Do not leave a row implying someone did work they did not do.
- Git authors seen in history: `annuushkaa`, `rheaparthiban`, `Shraddha`. Map these to members here: `annuushkaa` = Anushka Sharan; `rheaparthiban` = Rhea Parthiban (Member 1 analysis notes, final notebook commit 332b4e3); `Shraddha` = Shraddha PS (Member 3 quantiser); fourth member: [[ask teammate]].
- Every member must speak in the video (README §4.1).
