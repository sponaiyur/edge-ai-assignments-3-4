# The Doorbell That Reads Your Hand

AI255TBD Edge AI · Assignments 3 and 4 (combined) · **Team 15 "Perceptron"**
Members: Anushka Sharan (Member 1) · Anushka Sharan (Member 2) · Shraddha PS (Member 3) · [[Member 4 name]]
Video link: [[Google Drive link, "anyone with the link"]] · GitHub: https://github.com/sponaiyur/edge-ai-assignments-3-4 · Commit measured: [[sha]]

> Skeleton covering every item in README §4.2. Replace each `[[...]]`. All numbers for Tasks 6–9 must
> come from the physical board (`results_*.json`), never from Wokwi. Before exporting the PDF, check
> that the commit above is the one `scripts/check_submission.py` passed on.

## 1. Setup and team configuration
- TEAM = 15; data: 600 train / 120 held-out windows, 100 samples × 6 channels int16 at 50 Hz.
- Tool versions: notebook run (Tasks 1–6 outputs and the three quantised `.npz`, Anushka's laptop): Python 3.13.9,
  numpy 2.3.5, torch 2.12.1, matplotlib 3.10.6. Wokwi compile checks: arduino-cli 1.6.0, esp32 core 3.3.12.
  Board upload and `run_on_board.py` (Member 4's laptop): [[Member 4: Python, pyserial, Arduino IDE, esp32 core versions]]
- Board: ESP32-S3-DevKitC-1 N16R8; Tools: ESP32S3 Dev Module, USB CDC On Boot Enabled, OPI PSRAM.

## 2. Task 1: The sensor
**Figure 1: `gestures.png`** (gesture plot)
**Q1.** (Member 1, Anushka Sharan; from `gestures.png`)
Idle is nearly flat with small noise; the accelerometer still reads about 1 g, never 0, because gravity always acts on it.
Wave is a repeated sideways swing with a strong z gyro signal. Circle is smooth x and y acceleration a quarter-cycle out of phase.
Shake is fast, large swings that keep going for the whole window. Knock is a few short, sharp impacts separated by quiet gaps.
Tilt is one slow change in the direction of gravity, with gyro activity only while the hand is turning.
Knock and shake differ as burst-then-quiet versus continuous oscillation; tilt differs from the rest by a lasting shift in the accelerometer baseline.

## 3. Task 2: The float model
600 → 64 → 32 → 6, 40,742 parameters, 162,968 bytes float32. Held-out accuracy: 0.933 (112 of 120).

## 4. Task 3: Quantiser
8-bit check (notebook Task 3 output): float 0.933 vs int8 PTQ 0.933, same answer on 100.0% of windows.
**Q2.** [[Member 3]]  **Q3.** [[Member 3]]

## 5. Task 4 and 5: PTQ and QAT
**Table 1: PTQ vs QAT accuracy by weight bits** (from the run that saved the `.npz` files)

| bits | 8 | 6 | 4 | 3 | 2 |
|---|---|---|---|---|---|
| PTQ | 0.933 | 0.933 | 0.933 | 0.917 | 0.550 |
| QAT | 0.950 | 0.958 | 0.942 | 0.950 | 0.833 |

Float baseline: 0.933. (Notebook Task 4 and Task 5 outputs, commit `0124b77`.)

**Figure 2: `ptq_vs_qat.png`** (PTQ vs QAT)
**Q4.** [[Member 3]]  **Q5.** [[Member 3]]

## 6. Task 6: Onto the board
**Table 2: board vs laptop** (Task 6 notebook cell)

| model | laptop acc | board acc (c / ansi / simd) | same as laptop (c / ansi / simd) |
|---|---|---|---|
| float | 0.933 | 0.933 / n.a. / n.a. | 120/120 |
| ptq8 | 0.933 | 0.933 / 0.933 / 0.933 | 120 / 120 / 120 |
| ptq2 | 0.550 | 0.550 / 0.483 / 0.483 | 120 / 106 / 106 |
| qat2 | 0.833 | 0.833 / 0.842 / 0.842 | 120 / 114 / 114 |

**Q6.** [[Member 4]]

## 7. Task 7: Where does the model live?
**Table 3: placement timings, kernel c, µs** (warm / cold for flash, SRAM, PSRAM; `place_errors` lines)

| model | bytes | flash warm | flash cold | SRAM warm | SRAM cold | PSRAM warm | PSRAM cold |
|---|---|---|---|---|---|---|---|
| float | 162,968 | 6,465.2 | 6,465.1 | 2,241.6 | 2,243.7 | 3,972.0 | 3,972.1 |
| ptq8 | 41,048 | 3,883.6 | 3,887.3 | 3,262.2 | 3,265.4 | 3,703.9 | 3,708.2 |
| ptq2 | 41,048 | 3,882.7 | 3,886.4 | 3,261.3 | 3,264.3 | 3,703.0 | 3,707.4 |
| qat2 | 41,048 | 3,882.3 | 3,886.0 | 3,261.0 | 3,264.0 | 3,702.7 | 3,707.0 |

`place_errors` is empty in all four `results_*.json`: every model fitted in flash, SRAM and PSRAM.
(Notebook Task 7 output, from `results_*.json`, commit `332b4e3`.)
**Figure 3: `placement.png`** (placement)
Predictions recorded beforehand: see `docs/task7_8_predictions.md` (prediction vs actual).
**Q7.** [[Member 4 + Member 2]]  **Q8.** [[Member 4 + Member 2]]

## 8. Task 8: Faster maths
**Table 4: kernels, warm µs, speed-up, agreement with c** (SRAM placement)

| model | c | ansi | simd | ansi speed-up | simd speed-up | same answer as c (ansi / simd) |
|---|---|---|---|---|---|---|
| ptq8 | 3,262.2 | 2,239.0 | 632.7 | 1.46x | 5.16x | 120/120 / 120/120 |
| ptq2 | 3,261.3 | 2,239.1 | 632.7 | 1.46x | 5.15x | 106/120 / 106/120 |
| qat2 | 3,261.0 | 2,239.1 | 632.8 | 1.46x | 5.15x | 114/120 / 114/120 |

(Notebook Task 8 output, from `results_*.json`, commit `332b4e3`.)
**Q9.** [[Member 4]]  **Q10.** [[Member 4]]  **Q11.** [[Member 4 + Member 2]]

## 9. Task 9: The verdict
**Table 5: every version vs size, speed, accuracy** (bits, stored B, packed B, board acc, best µs, where)

| model | bits | stored B | packed B | acc c | acc best | best µs | where |
|---|---|---|---|---|---|---|---|
| float | 32 | 162,968 | 162,968 | 0.933 | 0.933 | 2,241.6 | sram+c |
| ptq8 | 8 | 41,048 | 41,048 | 0.933 | 0.933 | 632.7 | sram+simd |
| ptq2 | 2 | 41,048 | 10,568 | 0.550 | 0.483 | 632.7 | sram+simd |
| qat2 | 2 | 41,048 | 10,568 | 0.833 | 0.842 | 632.8 | sram+simd |

(Notebook Task 9 output, commit `332b4e3`. "acc best" is the accuracy of the fastest configuration, not the highest accuracy.)
**Figure 4: `verdict.png`** (verdict)
**Q12.** [[Member 4]]  **Q13.** [[Member 4 leads, all]]

## 10. The TODO functions, line by line
> README says "your four TODO functions", but the notebook has **five functions** to write:
> TODO 1 `quantise_tensor`, TODO 2a `calibrate`, TODO 2b `quantise`, TODO 3 `int_forward`,
> TODO 4 `fake_quant`. Explain all five.

### 10.1 TODO 1: `quantise_tensor(W, bits)`
[[code + line-by-line explanation in our own words]]
### 10.2 TODO 2a: `calibrate(params, Xcal)`
[[ ]]
### 10.3 TODO 2b: `quantise(params, act_max, bits)`
[[ ]]
### 10.4 TODO 3: `int_forward(layers, Xq)`
[[ ]]
### 10.5 TODO 4: `fake_quant(x, maxabs, bits)`
[[ ]]

## 11. What broke, and how we fixed it
Rows 1–6 are from `docs/setup_log.md`; row 7 is from Member 3's row in `docs/llm_log.md`. Member 4's part is still missing.

| # | What happened | Who | Fix / what we learned |
|---|---|---|---|
| 1 | `TEAMS.csv` was missing from the repo, so the team number was not in the files | Anushka (M1/M2) | Got team number 15 from the team; `TEAM = 15` is set in the notebook |
| 2 | Laptop Python is 3.13.9; README asks for 3.10–3.12 | Anushka (M1/M2) | Nothing installed: the notebook ran end to end without errors on 3.13.9 |
| 3 | Re-running the notebook on another machine gave slightly different QAT results (8-bit 0.950 vs 0.958, 2-bit 0.833 vs 0.825) | Anushka (M1/M2) | QAT is deterministic on one machine but not across machines. The three quantised `.npz` files were generated once on Anushka's laptop and the board results were measured from exactly those files (checker provenance 120/120) |
| 4 | First Wokwi simulator build put an 18 MB build folder inside `doorbell_gesture/` | Anushka (M2) | Deleted it; builds now use `--build-path wokwi/build/...` (git-ignored), and the checker flags `doorbell_gesture/build/` |
| 5 | First `check_submission.py` counted Task 6/7/9 cells as having outputs when they only printed "missing board results" (found by a fault-injection test) | Anushka (M2) | The check now requires a printed row for every model |
| 6 | `timeout` command not found on macOS when wrapping `jupyter nbconvert` | Anushka (M2) | Ran without it |
| 7 | `torch.clamp` TypeError in `fake_quant`: a NumPy scalar was passed where PyTorch expected a compatible value | Shraddha (M3) | Converted the scale with `torch.as_tensor` (from `docs/llm_log.md` row 6) |
| 8 | [[Member 4: board-side problems, e.g. ports, uploads, errors, and fixes]] | [[Member 4]] | [[ ]] |

## 12. LLM log
[[from `docs/llm_log.md`: what we asked, what it said, where it was wrong]]

## 13. Who did what
[[from `docs/contributions.md`]]

## Appendix: the four plots
| Figure | File | Made by |
|---|---|---|
| 1 | `gestures.png` | Task 1 cell |
| 2 | `ptq_vs_qat.png` | Task 5 cell |
| 3 | `placement.png` | Task 7 cell |
| 4 | `verdict.png` | Task 9 cell |
