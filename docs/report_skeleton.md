# The Doorbell That Reads Your Hand

AI255TBD Edge AI · Assignments 3 and 4 (combined) · **Team 15 "Perceptron"**
Members: Anushka Sharan (Member 1) · Varsha VS (Member 2) · Shraddha PS (Member 3) · Rhea Parthiban (Member 4)
Video: [Team 15 demonstration on Google Drive](https://drive.google.com/file/d/1m-2EGP7LQrvTk6uorXIQrapQizXdIQmd/view) · GitHub: https://github.com/sponaiyur/edge-ai-assignments-3-4 · Commit measured: 332b4e3

Hardware measurements in Tasks 6–9 come from the physical board result files.

## 1. Setup and team configuration
- TEAM = 15; data: 600 train / 120 held-out windows, 100 samples × 6 channels int16 at 50 Hz.
- Tool versions: notebook run (Tasks 1–6 outputs and the three quantised `.npz`, Anushka's laptop): Python 3.13.9,
  numpy 2.3.5, torch 2.12.1, matplotlib 3.10.6. Wokwi compile checks: arduino-cli 1.6.0, esp32 core 3.3.12.
  Board runner (Member 4's Windows laptop): Python 3.11.6 and pyserial 3.5. Arduino IDE and ESP32 core versions for the physical upload were not recorded.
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

### 10.1 TODO 1: `quantise_tensor(W, bits)`

```python
def quantise_tensor(W, bits):
    """Symmetric, per-tensor quantisation of a weight matrix.
    Returns (Wq, scale): Wq is an int8 array with values in -(2**(bits-1)-1) .. +(2**(bits-1)-1),
    and W is approximately Wq * scale.
    Clues: qmax = 2**(bits-1) - 1. The scale maps the largest |W| onto qmax.
    Round with np.floor(v + 0.5) (that is what the board does), then clip, then .astype(np.int8)."""

    # raise NotImplementedError("TODO 1: quantise_tensor")
    qmax=2**(bits-1) - 1
    s=np.max(np.abs(W))/qmax
    if not(s): s=1.0
    Wq=np.clip(np.floor(W/s + 0.5), -qmax, qmax).astype(np.int8)

    return Wq, s
```

Compute `qmax = 2**(bits-1) - 1` for the symmetric range. Divide the largest absolute weight by `qmax` to get one scale for the tensor. Use 1.0 as the scale if every weight is zero. Divide the weights by the scale, round with `floor(v + 0.5)`, clip to the symmetric limits and cast to int8. Return the integer array and scale.
### 10.2 TODO 2a: `calibrate(params, Xcal)`

```python
def calibrate(params, Xcal):
    """Run the FLOAT model on calibration data and return, for every layer, the largest |value|
    that flows INTO it: [max|input|, max of layer-0 output after ReLU, max of layer-1 output after ReLU]."""
    act_maxima=[]
    act_maxima.append(np.max(np.abs(Xcal))) # append the max to the activation maxima list

    for i in range(2):
        W,b = params[i]
        Z = Xcal @ W.T + b
        A=np.maximum(Z,0)
        act_maxima.append(np.max(np.abs(A)))
        Xcal=A

    return act_maxima
```

Record the absolute maximum of the calibration inputs. For each hidden layer, compute `Xcal @ W.T + b`, apply ReLU, record the activation maximum and use that activation as the next layer's input. Return the three input ranges in layer order.
### 10.3 TODO 2b: `quantise(params, act_max, bits)`

```python
def quantise(params, act_max, bits):
    """Post-training quantisation of the whole model.
    For every layer i, return a dict with:
      Wq        int8 weights from quantise_tensor(W, bits)
      w_scale   their scale
      in_scale  scale of the 8-bit activations coming INTO layer i  (= act_max[i] / 127)
      bq        int32 bias. Clue: the accumulator of layer i counts in units of in_scale * w_scale,
                so the bias must be expressed in the same units before it is added.
    Activations are always 8-bit; only the weights use `bits`."""
    # ===== TODO 2b =====
    layers = []
    for i, (W, b) in enumerate(params):
        Wq, w_scale = quantise_tensor(W, bits)
        in_scale = np.float32(act_max[i] / 127)
        bq = np.floor(b / (in_scale * w_scale) + 0.5).astype(np.int32)
        layers.append({
            'Wq': Wq,
            'w_scale': w_scale,
            'in_scale': in_scale,
            'bq': bq
        })

    return layers
```

For each layer, quantise its weights with `quantise_tensor`. Divide its calibrated input range by 127 to get the activation scale. Divide the biases by the product of the input and weight scales, round and cast to int32. Store the weights, bias and both scales in the layer record, then return the list of records.
### 10.4 TODO 3: `int_forward(layers, Xq)`

```python
def int_forward(layers, Xq):
    """Integer-only inference on quantised inputs."""
    for i, layer in enumerate(layers):
        Wq = layer['Wq'].astype(np.int32)
        bq = layer['bq'].astype(np.int32)

        # Accumulate in int32 to prevent int8 overflow.
        acc = Xq.astype(np.int32) @ Wq.T + bq

        if i < len(layers) - 1:
            # Requantisation multiplier for the next layer.
            M = np.float32(
                layer['in_scale'] * layer['w_scale']
                / layers[i + 1]['in_scale']
            )

            # Requantise and apply ReLU.
            Xq = np.clip(
                np.floor(acc.astype(np.float32) * M + 0.5),
                0,
                127
            ).astype(np.int8)

        else:
            # Convert final accumulator into floating-point scores.
            scores = (
                acc.astype(np.float32)
                * np.float32(layer['in_scale'])
                * np.float32(layer['w_scale'])
            )

    return scores
```

Cast the inputs, weights and bias to int32 before computing `Xq @ Wq.T + bq`. For each hidden layer, multiply the accumulator by the current input and weight scales divided by the next input scale. This implementation uses a float32 multiplier, rounds with `floor(v + 0.5)`, and clips to `[0, 127]` to combine ReLU with conversion back to int8. For the output layer, multiply by the input and weight scales to return real-valued scores.
### 10.5 TODO 4: `fake_quant(x, maxabs, bits)`

```python
def fake_quant(x, maxabs, bits):
    """For QAT, in PyTorch. Forward pass: return x rounded onto the `bits`-bit grid
    (same scale, rounding and clipping as quantise_tensor, but the result stays float).
    Backward pass: the gradient must flow as if there were no rounding (the straight-through
    estimator). Clue: return x + (q - x).detach(). Ask an LLM why this one line does both jobs."""

    qmax = 2 ** (bits - 1) - 1

    # Convert scale to a tensor matching x's dtype and device.
    scale = torch.as_tensor(
        maxabs / qmax,
        dtype=x.dtype,
        device=x.device
    )
    scale = torch.clamp(scale, min=torch.finfo(x.dtype).eps)

    # Quantise and dequantise.
    q = torch.clamp(
        torch.floor(x / scale + 0.5),
        -qmax,
        qmax
    ) * scale

    # Straight-Through Estimator.
    return x + (q - x).detach()
```

Compute the symmetric bound `qmax` and convert `maxabs / qmax` to a tensor on the same device and with the same dtype as `x`. Clamp the scale to at least machine epsilon. Divide by the scale, round, clip and multiply by the scale to put `q` back in float units. Return `x + (q - x).detach()` so training sees the rounded values in the forward pass and gradients flow through `x` in the backward pass.

The implemented functions are in [the notebook](../doorbell_gesture.ipynb) under Tasks 3 and 5.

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
The [team LLM log](llm_log.md) records each question, the advice and how we checked it. For deployment, Codex helped identify the gesture sketch, troubleshoot COM/UART and the partition scheme, explain the checkpoint export workflow, and draft demo narration. The initial setup assumed native USB and omitted the partition setting. The working setup used COM/UART and a built-in scheme. We checked the final performance claims against the board result files.

## 13. Who did what
- **Anushka Sharan (Member 1) — Data and baseline.** Set up the Team 15 data, produced the gesture plots, and ran the float baseline. Generated the deployment checkpoints from the team notebook and helped with the initial Wokwi validation, submission checker and Task 7–8 prediction log.
- **Varsha VS (Member 2) — Validation and coordination.** Owns reviewing the Wokwi pre-validation evidence, checking the reproducibility of model and result files, coordinating the report and LLM log, and checking the demo video, its sharing settings and the final submission checklist.
- **Shraddha PS (Member 3) — Quantisation and models.** Implemented symmetric quantisation, activation calibration, int32 bias conversion, integer inference and QAT with the straight-through estimator. Checked 8-bit prediction agreement with float and compared PTQ with QAT across weight precisions.
- **Rhea Parthiban (Member 4) — Physical board and hardware analysis.** Configured the ESP32-S3, uploaded and measured all four models, checked board predictions against NumPy, and compared memory placements and ESP-NN kernels. Prepared the PTQ2 and QAT2 board demonstration and the PTQ8 shipping recommendation.

Supporting commits and files are listed in the [team contributions](contributions.md).

## Appendix: the four plots
| Figure | File | Made by |
|---|---|---|
| 1 | `gestures.png` | Task 1 cell |
| 2 | `ptq_vs_qat.png` | Task 5 cell |
| 3 | `placement.png` | Task 7 cell |
| 4 | `verdict.png` | Task 9 cell |
