# Wokwi pre-validation workspace (Member 2)

This folder is for **pre-validation only**: it checks that the sketch compiles with esp32 core 3.x, that
the model header slots in, and (in the simulator) that the text commands answer.

> **Wokwi results are not evidence for this assignment's hardware questions.**
> Wokwi gives **no valid evidence for timing, for memory placement speed (flash vs SRAM vs PSRAM,
> warm vs cold), or for SIMD behaviour or speed-up.** It does not model the ESP32-S3's cache, flash
> or PSRAM bus timing, and by default it caps the simulated CPU at about 8 MHz. Every number in the
> report for Tasks 6–9 must come from the **physical ESP32-S3-DevKitC-1** via `run_on_board.py`
> (Member 4). Do not put any Wokwi timing in the report.

## Two builds. Do not mix them up.

| Build | Folder | FQBN options | Serial goes to | Use it for |
|---|---|---|---|---|
| **board** | `build/board/` | `CDCOnBoot=cdc,PSRAM=opi` | native USB (CDC) | the real board, matches README §2 (USB CDC On Boot: Enabled, PSRAM: OPI PSRAM) |
| **sim** | `build/sim/` | `CDCOnBoot=default,PSRAM=opi` | UART0 (TX/RX) | Wokwi only |

**Never upload `build/sim/` to the real board.** With USB CDC disabled, the sketch talks on UART0, so
`board_link.py` on the USB port would get `no PONG`. In practice Member 4 uploads from the Arduino IDE
with the README settings and does not use either folder here. The board build only shows that the
README configuration compiles.

`wokwi.toml` points only at `build/sim/`.

Commands used (run from the repo root, esp32 core 3.3.12, arduino-cli 1.6.0):

```
arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc,PSRAM=opi     --build-path wokwi/build/board doorbell_gesture
arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=default,PSRAM=opi --build-path wokwi/build/sim   doorbell_gesture
```

`--build-path` keeps all output in `wokwi/build/` (gitignored). Nothing is written into
`doorbell_gesture/`. Do **not** use `--export-binaries`, because it creates `doorbell_gesture/build/`
next to the sketch that must be submitted exactly as uploaded. `scripts/check_submission.py` flags
that folder if it appears.

## What was checked (2026-12-11)

> Update 2026-12-17: the committed `doorbell_gesture/model.h` is now the team `qat2` model (commit `332b4e3`),
> not the demo model. The compile sizes below are for the sketch as it was on 2026-12-11 and were not re-run.

| Check | Result |
|---|---|
| Board build, sketch as committed (`model.h` = **demo** model) | compiles: 368,088 B program (28%), 29,368 B globals |
| Sim build, same sketch | compiles: 344,571 B program (26%), 28,644 B globals |
| Team float model: `export_model.py model_float.npz --out <scratch copy>/model.h`, board build of that scratch copy | compiles: 487,924 B program (37%), 35,472 B globals. The committed `doorbell_gesture/model.h` was not touched. |
| ptq8 / ptq2 / qat2 headers | **not checked here** on 2026-12-11: the `.npz` files did not exist yet. They were added in commit `0124b77`; all three were then exported, uploaded and run on the physical board (`results_*.json`, commit `332b4e3`), which is stronger evidence than a compile check |
| `doorbell_gesture/` file hashes before and after both builds | unchanged |
| Simulator run of `smoke.test.yaml` | **passed on 2026-12-17** (see below) |

The board build's `sdkconfig` contains `CONFIG_ESP32S3_DATA_CACHE_32KB=y`. That is a configuration
fact about the build, not a measurement. It is relevant to Q7, because an int8 model's weights and
biases are 41,048 bytes, more than 32 KB.

## Files

- `diagram.json`: one `board-esp32-s3-devkitc-1` with `psramSize: 8`, `psramType: octal` (so `PLACE psram`
  and `BENCH cold=1` have PSRAM to use) and UART0 wired to the serial monitor. The `esp:TX`/`esp:RX` pin
  names follow Wokwi's general pattern; the 2026-12-17 smoke test confirmed they work.
- `wokwi.toml`: simulator firmware `build/sim/doorbell_gesture.ino.merged.bin` plus ELF.
- `smoke.test.yaml`: PING, INFO, KERNEL c, BENCH n=5, PLACE psram, PLACE flash. It sends byte arrays so
  the newline is explicit. Wokwi's scenario format is marked alpha; the 2026-12-17 run confirmed it works.

## Smoke test result (2026-12-17)

Run from this `wokwi/` folder on the **sim** build: `wokwi-cli . --scenario smoke.test.yaml`. **Passed.**

| Step | Result |
|---|---|
| PING | PONG |
| INFO | demo model, 8 MB PSRAM |
| KERNEL c | OK |
| BENCH | OK |
| PLACE psram / PLACE flash | OK |

Open questions, now answered:
- PSRAM emulation: **works** (INFO reports 8 MB PSRAM and `PLACE psram` returns OK).
- `esp:TX`/`esp:RX` pin names: **confirmed working**.
- SIMD kernel: **not tested**. The scenario only uses kernel `c`.

The simulated `BENCH` time (~62,883 µs) is **not valid evidence**. The physical board measured ~3,260 µs (kernel `c`, SRAM, warm) for the team int8 models; the simulator ran the demo-model build, so the two numbers are not even for the same model.

## How to run it

VS Code with the Wokwi extension: open this `wokwi/` folder and start the simulator. Or, from this folder,
with a Wokwi CI token set in the `WOKWI_CLI_TOKEN` environment variable (never commit the token):

```
wokwi-cli . --scenario smoke.test.yaml
```

After a new `model.h` is exported, rebuild **sim** before simulating. The simulator runs whatever
`model.h` was compiled in.

## Known leftovers

- `wokwi/build/` also holds an older flat build from 2026-12-05 (files directly in `wokwi/build/`,
  FQBN `CDCOnBoot=default,PSRAM=opi`, i.e. a simulator-style build). It was not created by these steps
  and is left in place. Delete it (gitignored, regenerable) so nobody mistakes it for a board image.
- `board_link.py` / `run_on_board.py` cannot talk to the simulator directly: they use
  `serial.Serial(port)`, which does not take `rfc2217://` URLs. The laptop also has no `pyserial`
  installed (see `docs/setup_log.md`).
