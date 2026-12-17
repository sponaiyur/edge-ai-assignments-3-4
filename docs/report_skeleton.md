# [[Report title]]: The Doorbell That Reads Your Hand

AI255TBD Edge AI · Assignments 3 and 4 (combined) · **Team 15 "Perceptron"**
Members: Anushka Sharan (Member 1) · Anushka Sharan (Member 2) · [[Member 3 name]] · [[Member 4 name]]
Video link: [[Google Drive link, "anyone with the link"]] · GitHub: https://github.com/sponaiyur/edge-ai-assignments-3-4 · Commit measured: [[sha]]

> Skeleton covering every item in README §4.2. Replace each `[[...]]`. All numbers for Tasks 6–9 must
> come from the physical board (`results_*.json`), never from Wokwi. Before exporting the PDF, check
> that the commit above is the one `scripts/check_submission.py` passed on.

## 1. Setup and team configuration
- TEAM = 15; data: 600 train / 120 held-out windows, 100 samples × 6 channels int16 at 50 Hz.
- Tool versions: [[Python, numpy, torch, Arduino IDE/arduino-cli, esp32 core 3.x version]]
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
8-bit check: float [[ ]] vs int8 PTQ [[ ]], same answer on [[ ]]% of windows.
**Q2.** [[Member 3]]  **Q3.** [[Member 3]]

## 5. Task 4 and 5: PTQ and QAT
**Table 1: PTQ vs QAT accuracy by weight bits** (from the run that saved the `.npz` files)

| bits | 8 | 6 | 4 | 3 | 2 |
|---|---|---|---|---|---|
| PTQ | [[ ]] | [[ ]] | [[ ]] | [[ ]] | [[ ]] |
| QAT | [[ ]] | [[ ]] | [[ ]] | [[ ]] | [[ ]] |

**Figure 2: `ptq_vs_qat.png`** (PTQ vs QAT)
**Q4.** [[Member 3]]  **Q5.** [[Member 3]]

## 6. Task 6: Onto the board
**Table 2: board vs laptop** (Task 6 notebook cell)

| model | laptop acc | board acc (c / ansi / simd) | same as laptop (c / ansi / simd) |
|---|---|---|---|
| float | [[ ]] | [[ ]] / n.a. / n.a. | [[ ]]/120 |
| ptq8 | [[ ]] | [[ ]] | [[ ]] |
| ptq2 | [[ ]] | [[ ]] | [[ ]] |
| qat2 | [[ ]] | [[ ]] | [[ ]] |

**Q6.** [[Member 4]]

## 7. Task 7: Where does the model live?
**Table 3: placement timings, kernel c, µs** (warm / cold for flash, SRAM, PSRAM; `place_errors` lines)
[[paste table]]
**Figure 3: `placement.png`** (placement)
Predictions recorded beforehand: see `docs/task7_8_predictions.md` (prediction vs actual).
**Q7.** [[Member 4 + Member 2]]  **Q8.** [[Member 4 + Member 2]]

## 8. Task 8: Faster maths
**Table 4: kernels, warm µs, speed-up, agreement with c**
[[paste table]]
**Q9.** [[Member 4]]  **Q10.** [[Member 4]]  **Q11.** [[Member 4 + Member 2]]

## 9. Task 9: The verdict
**Table 5: every version vs size, speed, accuracy** (bits, stored B, packed B, board acc, best µs, where)
[[paste table]]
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
[[collected from each member; Member 2's part is in `docs/setup_log.md`]]

| # | What happened | Who | Fix / what we learned |
|---|---|---|---|
| 1 | [[ ]] | [[ ]] | [[ ]] |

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
