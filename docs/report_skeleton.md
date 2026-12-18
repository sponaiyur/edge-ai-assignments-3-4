# The Doorbell That Reads Your Hand

AI255TBD Edge AI · Assignments 3 and 4 (combined) · **Team 15 "Perceptron"**
Members: Anushka Sharan (Member 1) · Varsha VS (Member 2) · Shraddha PS (Member 3) · Rhea Parthiban (Member 4)
Video: [Team 15 demonstration on Google Drive](https://drive.google.com/file/d/1m-2EGP7LQrvTk6uorXIQrapQizXdIQmd/view) · GitHub: https://github.com/sponaiyur/edge-ai-assignments-3-4 · Commit measured: 332b4e3

Hardware measurements in Tasks 6–9 come from the physical board result files.

## 1. Setup and team configuration
- TEAM = 15; data: 600 train / 120 held-out windows, 100 samples × 6 channels int16 at 50 Hz.
- Tool versions: notebook run (Tasks 1–6 outputs and the three quantised `.npz`, Anushka's laptop): Python 3.13.9,
  numpy 2.3.5, torch 2.12.1, matplotlib 3.10.6. Wokwi compile checks: arduino-cli 1.6.0, esp32 core 3.3.12.
  Board runner (Member 4's Windows laptop): Python 3.11.6 and pyserial 3.5. Physical upload (Member 4's Windows laptop, as reported by Rhea Parthiban): Arduino IDE 2.3.10, ESP32 core by Espressif Systems 3.3.12.
- Physical board: ESP32-S3-DevKitC-1 N16R8, 240 MHz, ESP32S3 Dev Module, 16 MB flash and OPI PSRAM. We used the COM/UART connector with USB CDC On Boot disabled and a built-in partition scheme.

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
**Q2.** The scale is the real value represented by one integer step. The zero point is the integer that represents real zero. Symmetric weights use zero point 0 and scale `max(abs(W)) / qmax`. For ReLU outputs an asymmetric signed representation can map zero to −128 and use the entire signed byte range for nonnegative values.

**Q3.** An input–weight product counts in units of `in_scale * w_scale`. Dividing the float bias by that product and rounding expresses it in the same units as the accumulator. The bias and sum use int32 to accommodate values beyond int8 range.

## 5. Task 4 and 5: PTQ and QAT
**Table 1: PTQ vs QAT accuracy by weight bits** (from the run that saved the `.npz` files)

| bits | 8 | 6 | 4 | 3 | 2 |
|---|---|---|---|---|---|
| PTQ | 0.933 | 0.933 | 0.933 | 0.917 | 0.550 |
| QAT | 0.950 | 0.958 | 0.942 | 0.950 | 0.833 |

Float baseline: 0.933. (Notebook Task 4 and Task 5 outputs, commit `0124b77`.)

**Figure 2: `ptq_vs_qat.png`** (PTQ vs QAT)
**Q4.** The large drop came at two bits, from 93.3% for float to 55.0% for PTQ. With symmetric quantisation, `qmax = 1`, so only −1, 0 and +1 remain. Many small weights round to zero and every surviving magnitude maps to the same step size within a layer.

**Q5.** QAT lets the model adapt to the coarse grid during training. Two-bit QAT reached 83.3% in the checkpoint run. `x + (q - x).detach()` evaluates to `q` in the forward pass. In backpropagation the detached term contributes no gradient, so the derivative through `x` is one.

## 6. Task 6: Onto the board
**Table 2: board vs laptop** (Task 6 notebook cell)

| model | laptop acc | board acc (c / ansi / simd) | same as laptop (c / ansi / simd) |
|---|---|---|---|
| float | 0.933 | 0.933 / n.a. / n.a. | 120/120 |
| ptq8 | 0.933 | 0.933 / 0.933 / 0.933 | 120 / 120 / 120 |
| ptq2 | 0.550 | 0.550 / 0.483 / 0.483 | 120 / 106 / 106 |
| qat2 | 0.833 | 0.833 / 0.842 / 0.842 | 120 / 114 / 114 |

**Q6.** The board's `c` kernel and NumPy agreed on the predicted class for all 120 held-out windows for every model. The quantised paths share the same scales, int8 values, int32 dot products and biases, clipping, and hidden-layer rounding rule. Float operations can round differently across platforms even when the winning class stays the same.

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
**Q7.** Memory placement affected warm timings too. For PTQ8 with `c`, warm means were 3,883.6 µs from flash, 3,262.2 µs from SRAM and 3,703.9 µs from PSRAM. The 41,048-byte quantised weights and biases exceed the 32 KiB data cache, so repeated scans can still miss. Internal SRAM avoids off-chip weight reads. Across the `c` runs, cold-minus-warm differences ranged from −0.09 to +4.40 µs, much smaller than the differences between placements.

**Q8.** All four models fit in SRAM and PSRAM. Before copying weights, free internal SRAM was 344,092 bytes for float and 350,188 bytes for each quantised build. The largest free block was 286,708 bytes. A contiguous 2 MiB model would require flash with a suitable partition or the board's 8 MiB PSRAM. Off-chip reads can incur cache misses, and a PSRAM copy uses capacity and adds a one-time load cost.

## 8. Task 8: Faster maths
**Table 4: kernels, warm µs, speed-up, agreement with c** (SRAM placement)

| model | c | ansi | simd | ansi speed-up | simd speed-up | same answer as c (ansi / simd) |
|---|---|---|---|---|---|---|
| ptq8 | 3,262.2 | 2,239.0 | 632.7 | 1.46x | 5.16x | 120/120 / 120/120 |
| ptq2 | 3,261.3 | 2,239.1 | 632.7 | 1.46x | 5.15x | 106/120 / 106/120 |
| qat2 | 3,261.0 | 2,239.1 | 632.8 | 1.46x | 5.15x | 114/120 / 114/120 |

(Notebook Task 8 output, from `results_*.json`, commit `332b4e3`.)
**Q9.** With warm SRAM, PTQ8 took 3,262.2 µs with `c`, 2,239.0 µs with ANSI and 632.7 µs with SIMD. ANSI was 1.46× as fast as `c`, and SIMD was 5.16× as fast. SIMD uses the S3's vector instructions for multiple int8 multiply-accumulates in the hidden layers.

**Q10.** ANSI and SIMD gave identical labels to each other. Relative to `c`, they agreed on 120/120 for PTQ8, 106/120 for PTQ2 and 114/120 for QAT2. ESP-NN's fixed-point requantisation rounds in two stages. A one-step activation difference can change the winning class when scores are close.

**Q11.** The ESP-NN routines called by the sketch expect signed int8 weights and activations with quantised bias and requantisation. The float checkpoint uses the sketch's float32 loop.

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
**Q12.** Four two-bit weight codes fit in one byte. Packing 40,640 weights would take 10,160 bytes, plus 408 bytes for the int32 biases, before metadata and alignment. Unpacking once at startup could save flash while keeping a byte-wide SRAM buffer for ESP-NN. Decoding during inference would add work and need a different kernel or an intermediate buffer.

**Q13.** Ship PTQ8 with SIMD. Keep the model in flash and copy its weights into internal SRAM at startup. This configuration matched float accuracy at 112/120 (93.3%), used 41,048 bytes for weights and biases, and averaged 632.7 µs warm and 635.2 µs cold. With SIMD, QAT2 reached 84.2% and PTQ2 reached 48.3%, with the same stored size and essentially the same latency as PTQ8. The recommendation is based on the synthetic held-out workload.

## 10. The TODO functions, line by line
> README says "your four TODO functions", but the notebook has **five functions** to write:
> TODO 1 `quantise_tensor`, TODO 2a `calibrate`, TODO 2b `quantise`, TODO 3 `int_forward`,
> TODO 4 `fake_quant`. Explain all five.

> All five function bodies are Shraddha's (commit `0e51815`, per `git blame`). Every statement below was checked against the
> committed notebook code, `doorbell_gesture/mlp.h`, `export_model.py` and the committed notebook outputs.

### 10.1 TODO 1: `quantise_tensor(W, bits)`
Turns one float weight matrix into small integers plus one scale. The scale is chosen so the largest weight lands exactly on the
largest allowed integer; every weight is then divided by the scale, rounded to the nearest integer (halves go up, as on the
board) and stored as int8. Afterwards W is approximately Wq × scale.

| Line(s) | What it does and why |
|---|---|
| `qmax=2**(bits-1) - 1` | The largest integer magnitude a signed `bits`-bit weight may use: 127 at 8 bits, 31 at 6, 7 at 4, 3 at 3 and 1 at 2. The range is kept symmetric (for example -127..127, never -128), which is why the zero point can stay 0 (Q2). |
| `s=np.max(np.abs(W))/qmax` | One scale for the whole matrix (per-tensor). Dividing the largest absolute weight by `qmax` makes that weight land exactly on ±`qmax`, so every weight fits and one integer step is worth `s` in real units. |
| `if not(s): s=1.0` | Guard for an all-zero matrix: the scale would be 0 and the next line would divide by zero. Any non-zero scale works there, because every weight then becomes 0. |
| `Wq=np.clip(np.floor(W/s + 0.5),`<br>`-qmax, qmax).astype(np.int8)` | `W/s` is each weight measured in grid steps. `np.floor(v + 0.5)` rounds to the nearest integer with halves going up: the docstring says this is what the board does, and `mlp.h` states that its "round" is `floor(x + 0.5)` in float32 so NumPy can match the board exactly. The clip to ±`qmax` is a safety net (by construction no weight exceeds `qmax` steps) that guarantees the range before the cast. `.astype(np.int8)` stores each weight in one byte, even at 2 bits, which is why Q12 is about packing. |
| `return Wq, s` | Returns the integers and their scale. The Task 3 check (cell 11) confirms it: at 8 bits the largest error is 0.0011594044, just under half a step (s/2 = 0.0011594403), and at 2 bits only -1, 0 and 1 are used. |

Drafted with an AI tool and reviewed by Shraddha PS (Member 3); see LLM log row 12.

### 10.2 TODO 2a: `calibrate(params, Xcal)`
Activations have no fixed range, so this runs the float model on calibration windows and records the largest value entering each
layer. Those three maxima later set the 8-bit activation scales.

| Line(s) | What it does and why |
|---|---|
| `act_maxima=[]`<br>`act_maxima.append(np.max(np.abs(Xcal)))` | The first entry is the largest absolute value of the normalised input, the range entering layer 0. The input can be negative, so the absolute value matters here. Our run gave 9.93 (cell 14). |
| `for i in range(2):` | Loops over the two hidden layers only. The last layer's output feeds no further layer, so it needs no 8-bit range. The `2` is fixed for this 600 → 64 → 32 → 6 network. |
| `W,b = params[i]`<br>`Z = Xcal @ W.T + b`<br>`A=np.maximum(Z,0)` | Runs layer i of the float model on all calibration windows at once: the same matrix product, bias and ReLU as `float_forward`. |
| `act_maxima.append(np.max(np.abs(A)))` | Records the largest value leaving layer i, which is the value entering layer i+1. After ReLU every value is at least 0, so `np.abs` changes nothing here. Our run gave 28.97 and 41.39. |
| `Xcal=A` | Feeds the activations forward so the next iteration measures the next layer. |
| `return act_maxima` | Three maxima, one per layer input. The calibration set is 300 training windows picked with a fixed seed (cell 14). Because the plain maximum is used, a test value above it is clipped: to ±127 by `quantise_input` at the input, and to 127 by `int_forward` in the hidden layers. |

Drafted with an AI tool and reviewed by Shraddha PS (Member 3); see LLM log row 12.

### 10.3 TODO 2b: `quantise(params, act_max, bits)`
Builds the whole integer model: for every layer it quantises the weights with TODO 1, sets the 8-bit scale of the activations coming
in, and converts the float bias into an int32 in the same units as the layer's integer accumulator.

| Line(s) | What it does and why |
|---|---|
| `layers = []`<br>`for i, (W, b) in enumerate(params):` | Builds one dictionary per layer, in order. |
| `Wq, w_scale = quantise_tensor(W, bits)` | Quantises the weight matrix with TODO 1 at the requested bit width (8, 6, 4, 3 or 2). |
| `in_scale = np.float32(act_max[i] / 127)` | Activations are always 8-bit, whatever `bits` is: the calibrated maximum entering layer i maps onto 127. It is kept as float32, the precision the board uses for its scales (`export_model.py` writes them as float32). |
| `bq = np.floor(b / (in_scale * w_scale)`<br>`+ 0.5).astype(np.int32)` | The accumulator adds products of an input integer (worth `in_scale`) and a weight integer (worth `w_scale`), so it counts in units of `in_scale * w_scale` (Q3). Dividing the float bias by that unit puts it in the same units, so it can be added straight to the accumulator, rounded half-up like everything else. It must be int32: these units are tiny, so the numbers are large. In `model_ptq8.npz` the largest absolute bias per layer is 1190, 502 and 182, beyond the int8 limit of 127. `export_model.py` checks that every bias fits in int32. |
| `layers.append({'Wq': Wq, 'w_scale': w_scale,`<br>`'in_scale': in_scale, 'bq': bq})` | Stores what `int_forward` and the board need for each layer. `save_int` (cell 26) writes these four keys per layer into the model files. |
| `return layers` | The same function is used for PTQ on the float weights (Task 4) and, after QAT, on the fine-tuned weights with the same `ACT_MAX` (cell 23), so both paths quantise identically. |

Drafted with an AI tool and reviewed by Shraddha PS (Member 3); see LLM log row 12.

### 10.4 TODO 3: `int_forward(layers, Xq)`
Runs the quantised model using only integers between layers: integer dot products plus the int32 bias, then a rescale back to
8 bits (with ReLU) for the next layer. Only the last layer is turned back into real-valued scores. It follows the same steps as the
board's plain `c` kernel in `mlp.h`.

| Line(s) | What it does and why |
|---|---|
| `for i, layer in enumerate(layers):`<br>`Wq = layer['Wq'].astype(np.int32)`<br>`bq = layer['bq'].astype(np.int32)` | Goes layer by layer. The int8 weights are widened to int32 before multiplying: one int8 × int8 product can reach 127 × 127 = 16,129, and layer 0 adds up 600 of them, far beyond int8 but within int32 (the code comment: "Accumulate in int32 to prevent int8 overflow"). |
| `acc = Xq.astype(np.int32) @ Wq.T + bq` | Integer dot products plus the int32 bias, all in units of `in_scale * w_scale`. This is exact integer arithmetic, step 3 in `mlp.h`: `acc = bias_q + sum(w_q * a_q)`. |
| `M = np.float32(layer['in_scale'] * layer['w_scale']`<br>`/ layers[i + 1]['in_scale'])` | For hidden layers, the requantisation multiplier. The real value is acc × in_scale × w_scale; dividing by the next layer's `in_scale` turns it into the next layer's 8-bit input units. `mlp.h` defines `REQUANT[layer]` with the same formula. |
| `Xq = np.clip(np.floor(acc.astype(np.float32) * M`<br>`+ 0.5), 0, 127).astype(np.int8)` | Rescales, rounds half-up and converts back to int8. The lower clip at 0 is the ReLU (negative values become 0); the upper clip at 127 saturates anything above the calibrated range. The board's `c` kernel does the same: `floorf((float)acc * REQUANT[l] + 0.5f)`, clamped to 0..127. That is why kernel `c` gave the same answer as `int_forward` on 120/120 windows for ptq8, ptq2 and qat2 (Q6, Table 2). ESP-NN (`ansi`, `simd`) does this step with a fixed-point multiplier and a shift instead, which is why it sometimes differs (Q10). |
| `scores = (acc.astype(np.float32)`<br>`* np.float32(layer['in_scale'])`<br>`* np.float32(layer['w_scale']))` | Last layer: no ReLU and no requantisation; the accumulator is scaled back to real-valued class scores (on the board: `acc * OUT_SCALE`, always with the plain loop). The predicted gesture is the `argmax`, which this positive scaling does not change. |
| `return scores` | Scores for the 6 classes. The Task 3 check (cell 17): at 8 bits the integer path gives the same answer as the float model on 100.0% of windows (accuracy 0.933 for both). |

Drafted with an AI tool and reviewed by Shraddha PS (Member 3); see LLM log row 12.

### 10.5 TODO 4: `fake_quant(x, maxabs, bits)`
Used during QAT. In the forward pass it snaps values onto the same integer grid as `quantise_tensor` (same scale, rounding and
clipping) but keeps them as floats, so the network trains on exactly the values the integer model will use. In the backward pass
it lets gradients through as if no rounding had happened (the straight-through estimator).

| Line(s) | What it does and why |
|---|---|
| `qmax = 2 ** (bits - 1) - 1` | The same symmetric limit as TODO 1. |
| `scale = torch.as_tensor(maxabs / qmax,`<br>`dtype=x.dtype, device=x.device)` | One step size, from the same formula as `quantise_tensor` (weights) and `quantise` (activations: act_max / 127 at 8 bits). `maxabs` arrives as a NumPy float32 for activations (`ACT_MAX`) and as a torch tensor for weights, so it is turned into a tensor with the dtype and device of `x`. This conversion fixed the `torch.clamp` TypeError recorded in LLM log row 6. |
| `scale = torch.clamp(scale,`<br>`min=torch.finfo(x.dtype).eps)` | Keeps the scale above zero so `x / scale` cannot divide by zero; it plays the role of the `s=1.0` guard in TODO 1. |
| `q = torch.clamp(torch.floor(x / scale + 0.5),`<br>`-qmax, qmax) * scale` | Rounds onto the grid with the same half-up rule and clips to ±`qmax`, then multiplies back by the scale. `q` is a float tensor that holds only values the integer model can represent. For activations the clip matches the saturation in `quantise_input` and `int_forward`. |
| `return x + (q - x).detach()` | The straight-through estimator. Forward: x + (q - x) = q, so the network sees the rounded values. Backward: `.detach()` removes (q - x) from the gradient, so the gradient passes through x unchanged, as if there were no rounding (Q5). |
| caller, `MLP.forward` (cell 7):<br>`fake_quant(fc.weight,`<br>`fc.weight.detach().abs().max(), self.fq['bits'])` | Where it is used: with `fq` set, the weights pass through at `bits` using their current largest absolute value (recomputed every step, as `quantise_tensor` will do on the final weights), and the input and hidden activations pass through at 8 bits using the calibrated `ACT_MAX`. |

Drafted with an AI tool and reviewed by Shraddha PS (Member 3); see LLM log row 12.

## 11. What broke, and how we fixed it
Rows 1–6 draw on `docs/setup_log.md`. Rows 7–9 draw on the quantisation and board setup entries in `docs/llm_log.md`.

| # | What happened | Who | Fix / what we learned |
|---|---|---|---|
| 1 | `TEAMS.csv` was missing from the repo, so the team number was not in the files | Anushka (M1/M2) | Got team number 15 from the team; `TEAM = 15` is set in the notebook |
| 2 | Laptop Python is 3.13.9; README asks for 3.10–3.12 | Anushka (M1/M2) | Nothing installed: the notebook ran end to end without errors on 3.13.9 |
| 3 | Re-running the notebook on another machine gave slightly different QAT results (8-bit 0.950 vs 0.958, 2-bit 0.833 vs 0.825) | Anushka (M1/M2) | QAT is deterministic on one machine but not across machines. The three quantised `.npz` files were generated once on Anushka's laptop and the board results were measured from exactly those files (checker provenance 120/120) |
| 4 | First Wokwi simulator build put an 18 MB build folder inside `doorbell_gesture/` | Anushka (M2) | Deleted it; builds now use `--build-path wokwi/build/...` (git-ignored), and the checker flags `doorbell_gesture/build/` |
| 5 | First `check_submission.py` counted Task 6/7/9 cells as having outputs when they only printed "missing board results" (found by a fault-injection test) | Anushka (M2) | The check now requires a printed row for every model |
| 6 | `timeout` command not found on macOS when wrapping `jupyter nbconvert` | Anushka (M2) | Ran without it |
| 7 | `torch.clamp` TypeError in `fake_quant`: a NumPy scalar was passed where PyTorch expected a compatible value | Shraddha (M3) | Converted the scale with `torch.as_tensor` (from `docs/llm_log.md` row 6) |
| 8 | The native USB connector did not work in the Windows setup | Rhea (M4) | Used COM/UART with USB CDC On Boot disabled. Verified serial communication and model identity with `INFO`. |
| 9 | The Custom partition scheme failed to compile because `partitions.csv` was missing | Rhea (M4) | Switched to a built-in partition scheme. Arduino completed the upload and verified the flash write. |

## 12. LLM log
The full [team LLM log](llm_log.md) goes into the report unshortened: every row of every member (rows 1–12), the reminders, the "Where the LLM was wrong" list and the correction note for row 7.

## 13. Who did what
Video: https://drive.google.com/file/d/1m-2EGP7LQrvTk6uorXIQrapQizXdIQmd/view?usp=drive_link

- **Anushka Sharan (Member 1) — Data and baseline.** Set `TEAM = 15` in the notebook, produced the Task 1 gesture plot and ran the Task 2 float baseline (`model_float.npz`; 0.933, 112 of 120 held-out windows). Generated `model_ptq8.npz`, `model_ptq2.npz` and `model_qat2.npz` on her laptop, with the notebook outputs through the Task 6 save cell. Regenerated `ptq_vs_qat.png` to match the committed results. Wrote `scripts/check_submission.py` and the docs: setup log, submission checklist, Task 7 and 8 predictions (recorded before any board results) with their scoring against `results_*.json`, and the report skeleton with Tables 1–5. Ran the Wokwi compile checks and the Wokwi smoke test. Wrote LLM log rows 1–3 and 12.
  Commits and files: `64ee8dc`: `TEAM = 15`, `gestures.png`, `model_float.npz`, notebook Tasks 1–2. `0124b77`: the three quantised `.npz` files and notebook outputs through the Task 6 save cell. `fe812f3`, `c97e984`, `5c6af8b`, `26539e6`: `scripts/check_submission.py`, `docs/setup_log.md`, `docs/submission_checklist.md`, `docs/task7_8_predictions.md`, `docs/report_skeleton.md`, `docs/llm_log.md`, `docs/contributions.md`, `wokwi/`. `6251ad7`: Wokwi smoke test. `1e474e3`: regenerated `ptq_vs_qat.png`.
  Video part: Introduces the team and project, shows `gestures.png` and the six gestures, explains the data (100 samples × 6 channels, per-channel normalisation, 600-64-32-6 MLP) and shows the float baseline result (112/120, 93.3%).
- **Varsha VS (Member 2) — Validation and coordination.** Owns reviewing the Wokwi pre-validation evidence, checking the reproducibility of model and result files, coordinating the report and LLM log, and checking the demo video, its sharing settings and the final submission checklist.
  Video part: Explain validation, Wokwi pre-checks and board setup troubleshooting.
- **Shraddha PS (Member 3) — Quantisation and models.** Wrote the quantiser and its five TODO functions (TODO 1 `quantise_tensor`, 2a `calibrate`, 2b `quantise`, 3 `int_forward`, 4 `fake_quant`): symmetric per-tensor weight quantisation, activation calibration, int32 bias quantisation, integer-only inference, and fake quantisation with the straight-through estimator for QAT. Completed Tasks 3 to 5 with the Q2–Q5 answers: validated 8-bit PTQ against the float baseline, evaluated PTQ at 8, 6, 4, 3 and 2 bits, ran QAT and made the first PTQ-versus-QAT plot. Wrote LLM log rows 4–7 and her video part. The committed `model_ptq8.npz`, `model_ptq2.npz` and `model_qat2.npz` were generated from this code on Anushka's laptop (`0124b77`).
  Commits and files: `0e51815`: `doorbell_gesture.ipynb` (quantiser, five TODO functions, Tasks 3–5, Q2–Q5 answers) and the first `ptq_vs_qat.png` (regenerated by Anushka in `1e474e3`). `0342451`: `docs/llm_log.md` rows 4–7 and the Member 3 row of `docs/contributions.md`.
  Video part: Explain the quantisation pipeline, how scales and int32 biases are used in integer inference, the difference between PTQ and QAT, and the effect of reducing weight precision on accuracy.
- **Rhea Parthiban (Member 4) — Physical board and hardware analysis.** Configured the ESP32-S3, uploaded and measured all four models, checked board predictions against NumPy, and compared memory placements and ESP-NN kernels. Prepared the PTQ2 and QAT2 board demonstration and the PTQ8 shipping recommendation.
  Commits and files: `332b4e3`: notebook Tasks 6–9 outputs and Q6–Q13 answers, the four `results_*.json` board result files, `doorbell_gesture/model.h`, `placement.png` and `verdict.png`. `c46b8d2`: `docs/member1-handoff.md` and notebook baseline observations. `a9df1dc`: `docs/llm_log.md` rows 8–11. `8161953`, `b2fb4e0`, `f7b7db3`, `8696eb4`: `docs/report_skeleton.md`, `docs/contributions.md`, `docs/submission_checklist.md`, `docs/team15-report.pdf` and the video link.
  Video part: Demonstrate `ptq2` and `qat2` on the board, explain placement and SIMD timings, and present the shipping recommendation.

The same entries, with the planned roles, are in the [team contributions](contributions.md).

## Appendix: the four plots
| Figure | File | Made by |
|---|---|---|
| 1 | `gestures.png` | Task 1 cell |
| 2 | `ptq_vs_qat.png` | Task 5 cell |
| 3 | `placement.png` | Task 7 cell |
| 4 | `verdict.png` | Task 9 cell |
