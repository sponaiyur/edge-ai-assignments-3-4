# Task 7 and Task 8: predictions written BEFORE any board results

**Recorded:** 2026-12-11 18:29 +0530 (real time of writing; not backdated)
**State of the repo at that time:** no `results_*.json` anywhere in the repo (root, `results/`, or
elsewhere), and only `model_float.npz` saved. No board measurement had been taken by anyone, so nothing
below could have been influenced by real Task 7/8 numbers.
**Source:** LLM prediction, requested by Member 2 as README §3 asks ("Before you look at task 7 and 8
results, ask an LLM to predict them"). LLM/tool used: Claude Code (Anthropic). Prompt (summary): asked Claude Code to record
predictions for Task 7 and 8 (placement across flash/SRAM/PSRAM warm and cold, cache effects, ESP-NN `ansi` and
`simd` speed-ups, 2-bit agreement) before any board results existed, using the firmware settings it read from the
sketch build.
Key lines are copied into `docs/llm_log.md` (row 1). The "Actual" and "Right?" columns were filled on 2026-12-17 from
the four `results_*.json` files (commit `332b4e3`).

Facts used, all from the repo or the build, none measured:
- Weights and biases as stored on the board (`mlpWeightBytes()`): float = 162,968 B; ptq8 = ptq2 = qat2 =
  41,048 B (40,640 int8 weights + 102 int32 biases). The 2-bit models are stored one weight per byte.
- The board build's `sdkconfig` has `CONFIG_ESP32S3_DATA_CACHE_32KB=y`: a 32 KB data cache. `evictCache()`
  reads 256 KB of PSRAM to empty it.
- `mlp.h` uses ESP-NN only for the two hidden layers. Input quantisation (600 float divides) and the
  last layer always use the plain C loop.

## Task 7: placement (kernel c)

| # | Prediction | Confidence | Actual (from `results_*.json`) | Right? |
|---|---|---|---|---|
| P7.1 | All four models fit in PSRAM (8 MB). All three int8 models fit in internal SRAM. | high | Yes. `place_errors` is empty in all four `results_*.json`, and every model has flash, SRAM and PSRAM bench rows. | Yes |
| P7.2 | float (163 KB, +alignment) probably **also fits** in SRAM. Free internal heap after boot is likely ~250–300 KB, so the largest free block should exceed 163 KB. If it fails, the `ERR place=sram` line reports need vs largest block, and that is a result, not a bug. | medium | float placed in SRAM (no `place_errors`; SRAM c warm 2,241.6 µs). INFO: `sram_free` 344,092 B (float) / 350,188 B (int8 models), `sram_largest` 286,708 B, both above the ~250–300 KB guessed. | Partly: fits, yes; free SRAM was higher than guessed |
| P7.3 | int8 models, **warm**: SRAM fastest. Flash and PSRAM a bit slower even warm, because 41 KB of weights does not fit in a 32 KB data cache, so some lines are re-fetched every inference. Expect flash/PSRAM warm within ~1.0–1.5x of SRAM. | medium | ptq8 c warm: SRAM 3,262.2 µs, PSRAM 3,703.9 µs (1.14x), flash 3,883.6 µs (1.19x). SRAM fastest. | Yes |
| P7.4 | int8 models, **cold**: SRAM cold ≈ SRAM warm (no cache involved). Flash cold and PSRAM cold clearly slower than warm. PSRAM (octal) cold somewhat faster than flash (quad) cold. | medium | ptq8 c: SRAM cold 3,265.4 vs warm 3,262.2 µs. Flash cold 3,887.3 vs warm 3,883.6 µs (+3.7 µs); PSRAM cold 3,708.2 vs warm 3,703.9 µs (+4.3 µs). PSRAM cold < flash cold. | Partly: SRAM and PSRAM-vs-flash right; flash/PSRAM cold were only ~0.1% slower than warm, not clearly slower |
| P7.5 | float, warm: 163 KB is about 5x the cache, so flash and PSRAM are much slower than SRAM even warm (~2–4x). Cold adds less on top, because warm runs already miss most of the time. | medium | float c warm: SRAM 2,241.6 µs, flash 6,465.2 µs (2.88x), PSRAM 3,972.0 µs (1.77x). Cold: flash 6,465.1, PSRAM 3,972.1 µs (no change). | Partly: flash in 2–4x and cold adds nothing; PSRAM only 1.77x |
| P7.6 | Order of magnitude, int8 kernel c, SRAM warm: roughly 0.3–1 ms per inference at 240 MHz. float c, SRAM warm: roughly 1–3 ms. | low | int8 c SRAM warm: 3,262.2 µs (ptq8), 3,261.3 (ptq2), 3,261.0 (qat2). float c SRAM warm: 2,241.6 µs. | Partly: float in range; int8 about 3–11x slower than predicted, and slower than float |
| P7.7 | ptq2 and qat2 time the same as ptq8 (same bytes, same loop; the bit width only changes the values). | high | c warm, ptq8 / ptq2 / qat2: flash 3,883.6 / 3,882.7 / 3,882.3; SRAM 3,262.2 / 3,261.3 / 3,261.0; PSRAM 3,703.9 / 3,703.0 / 3,702.7 µs. | Yes |

## Task 8: kernels (int8 models)

| # | Prediction | Confidence | Actual (from `results_*.json`) | Right? |
|---|---|---|---|---|
| P8.1 | `simd` faster than `c`: about 2–5x end to end. The hidden-layer matmul gets more than that, but input quantisation and the last layer stay in plain C. | medium | ptq8 warm, c ÷ simd: SRAM 3,262.2 / 632.7 = 5.16x; PSRAM 3,703.9 / 1,264.4 = 2.93x; flash 3,883.6 / 2,080.8 = 1.87x. (ptq2, qat2 within 0.01x of these.) | Partly: PSRAM in range; SRAM slightly above 5x, flash below 2x |
| P8.2 | `ansi` about the same as `c` (0.8–1.3x): it is portable C doing the same multiply-adds. The speed-up comes from the S3 vector instructions, not from ESP-NN as a library. | medium | ptq8 warm, c ÷ ansi: SRAM 3,262.2 / 2,239.0 = 1.46x; PSRAM 3,703.9 / 2,681.3 = 1.38x; flash 3,883.6 / 2,862.6 = 1.36x. | No: `ansi` was 1.36–1.46x faster than `c`, above the 0.8–1.3x range |
| P8.3 | `ansi` and `simd` give identical answers to each other (same fixed-point requantise maths). | high | `ansi` vs `simd` answers: 120/120 for ptq8, ptq2 and qat2. | Yes |
| P8.4 | Against `c`: ptq8 agrees on 118–120/120. ptq2/qat2 disagree on a few more windows (maybe 115–120/120), because coarse weights produce more near-tie scores and the int32-multiplier+shift requantise rounds differently from `floorf(acc*REQUANT+0.5)`. | medium | Agreement with `c` (ansi and simd the same): ptq8 120/120, ptq2 106/120, qat2 114/120. | Partly: ptq8 right; ptq2 and qat2 disagreed more than the 115–120 predicted |
| P8.5 | float: `KERNEL ansi`/`simd` returns `ERR this is a float model: ESP-NN only runs int8 layers`; `run_on_board.py` only runs `c`. | high | `results_float.json` has `kernels = c` and only `c` in `accuracy` and `bench`, so `run_on_board.py` ran only `c`. The `ERR` reply text is not stored in the JSON: not measured. | Partly: only-`c` part yes; `ERR` text not measured |
| P8.6 | Board kernel `c` matches the laptop `int_forward` on 120/120 for every int8 model, if the `.npz` measured is the one committed (checked by `scripts/check_submission.py`). | high | Not in the JSON alone. Comparing the JSON answers with the laptop forward pass of the committed `.npz` files (`scripts/check_submission.py`, and the notebook's Task 6 output): kernel `c` matches on 120/120 for ptq8, ptq2 and qat2. | Yes |
