# Task 7 and Task 8: predictions written BEFORE any board results

**Recorded:** 2026-12-11 18:29 +0530 (real time of writing; not backdated)
**State of the repo at that time:** no `results_*.json` anywhere in the repo (root, `results/`, or
elsewhere), and only `model_float.npz` saved. No board measurement had been taken by anyone, so nothing
below could have been influenced by real Task 7/8 numbers.
**Source:** LLM prediction, requested by Member 2 as README §3 asks ("Before you look at task 7 and 8
results, ask an LLM to predict them"). LLM/tool used: [[fill in]]. Prompt: [[paste or summarise]].
**Copy the key lines into `docs/llm_log.md`**, and after Member 4's runs fill the "actual" column.

Facts used, all from the repo or the build, none measured:
- Weights and biases as stored on the board (`mlpWeightBytes()`): float = 162,968 B; ptq8 = ptq2 = qat2 =
  41,048 B (40,640 int8 weights + 102 int32 biases). The 2-bit models are stored one weight per byte.
- The board build's `sdkconfig` has `CONFIG_ESP32S3_DATA_CACHE_32KB=y`: a 32 KB data cache. `evictCache()`
  reads 256 KB of PSRAM to empty it.
- `mlp.h` uses ESP-NN only for the two hidden layers. Input quantisation (600 float divides) and the
  last layer always use the plain C loop.

## Task 7: placement (kernel c)

| # | Prediction | Confidence | Actual (Member 4 fills) |
|---|---|---|---|
| P7.1 | All four models fit in PSRAM (8 MB). All three int8 models fit in internal SRAM. | high | |
| P7.2 | float (163 KB, +alignment) probably **also fits** in SRAM. Free internal heap after boot is likely ~250–300 KB, so the largest free block should exceed 163 KB. If it fails, the `ERR place=sram` line reports need vs largest block, and that is a result, not a bug. | medium | |
| P7.3 | int8 models, **warm**: SRAM fastest. Flash and PSRAM a bit slower even warm, because 41 KB of weights does not fit in a 32 KB data cache, so some lines are re-fetched every inference. Expect flash/PSRAM warm within ~1.0–1.5x of SRAM. | medium | |
| P7.4 | int8 models, **cold**: SRAM cold ≈ SRAM warm (no cache involved). Flash cold and PSRAM cold clearly slower than warm. PSRAM (octal) cold somewhat faster than flash (quad) cold. | medium | |
| P7.5 | float, warm: 163 KB is about 5x the cache, so flash and PSRAM are much slower than SRAM even warm (~2–4x). Cold adds less on top, because warm runs already miss most of the time. | medium | |
| P7.6 | Order of magnitude, int8 kernel c, SRAM warm: roughly 0.3–1 ms per inference at 240 MHz. float c, SRAM warm: roughly 1–3 ms. | low | |
| P7.7 | ptq2 and qat2 time the same as ptq8 (same bytes, same loop; the bit width only changes the values). | high | |

## Task 8: kernels (int8 models)

| # | Prediction | Confidence | Actual (Member 4 fills) |
|---|---|---|---|
| P8.1 | `simd` faster than `c`: about 2–5x end to end. The hidden-layer matmul gets more than that, but input quantisation and the last layer stay in plain C. | medium | |
| P8.2 | `ansi` about the same as `c` (0.8–1.3x): it is portable C doing the same multiply-adds. The speed-up comes from the S3 vector instructions, not from ESP-NN as a library. | medium | |
| P8.3 | `ansi` and `simd` give identical answers to each other (same fixed-point requantise maths). | high | |
| P8.4 | Against `c`: ptq8 agrees on 118–120/120. ptq2/qat2 disagree on a few more windows (maybe 115–120/120), because coarse weights produce more near-tie scores and the int32-multiplier+shift requantise rounds differently from `floorf(acc*REQUANT+0.5)`. | medium | |
| P8.5 | float: `KERNEL ansi`/`simd` returns `ERR this is a float model: ESP-NN only runs int8 layers`; `run_on_board.py` only runs `c`. | high | |
| P8.6 | Board kernel `c` matches the laptop `int_forward` on 120/120 for every int8 model, if the `.npz` measured is the one committed (checked by `scripts/check_submission.py`). | high | |
