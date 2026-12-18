# Setup log: Anushka's laptop (macOS), 2026-12-11

> Updated 2026-12-17 against commit `332b4e3`: the three quantised `.npz` files (commit `0124b77`) and the
> four `results_*.json` plus `placement.png` and `verdict.png` (commit `332b4e3`) are now in the repo.
> Lines below dated 2026-12-11 describe the repo as it was that day. Re-checked against HEAD `b40629b`: later
> commits changed only `docs/` and `wokwi/README.md`; pyserial is still not installed, and the root
> `__pycache__/` and the old flat `wokwi/build/` files are still present (all ignored by git).

This records only what actually happened on this machine. Nothing was installed or changed in the system
Python. arduino-cli and the esp32 core were already present before this session.

## Python
- `python3` is Anaconda **Python 3.13.9** (`/opt/anaconda3/bin/python3`). README §2 asks for **3.10 to 3.12**.
- Packages present: numpy 2.3.5, torch 2.12.1, matplotlib 3.10.6.
- **pyserial is not installed** (`import serial` fails), so `board_link.py` / `run_on_board.py` cannot run
  on this laptop as it is. Not installed (out of scope for Member 2). Whoever drives the board needs `pip install pyserial` on their laptop.
- The committed notebook's metadata says it was last run with Python 3.13.5, so another member also used 3.13.

## Notebook ran fine locally (on a scratch copy, not in the repo)
- Executed `doorbell_gesture.ipynb` end to end with `jupyter nbconvert --execute`, **twice**, in a copy of
  the repo in a temp folder. No errors. Tasks 6–9 cells only printed "missing board results" because no
  `results_*.json` existed yet on 2026-12-11. They were added later in commit `332b4e3`.
- Python 3.13.9 caused no problem.
- `model_float.npz` produced by the run is **byte-identical** to the committed one
  (sha256 `c5bd819d3fb7cde0a6f611e1e7ce665bca3d5f63b02980a6a66d2ad8a03a7bca`).
- The two local runs gave identical ptq2 and qat2 files (same sha256), so on the same machine the notebook is deterministic.
- **But the result differs from Shraddha's original committed outputs** (commit 0e51815, made on her
  machine). In commit 0124b77 those outputs were replaced by the ones generated on my laptop. The three
  quantised `.npz` files in the repo (`model_ptq8.npz`, `model_ptq2.npz`, `model_qat2.npz`) also come from my
  laptop and must not be regenerated on another machine.

  | | Shraddha's machine (commit 0e51815, replaced) | my laptop (committed in 0124b77) |
  |---|---|---|
  | Task 3 "8-bit largest error" | 0.0011594379 | 0.0011594044 |
  | QAT 8 / 6 / 4 / 3 / 2-bit | 0.958 / 0.958 / 0.950 / 0.933 / 0.825 | 0.950 / 0.958 / 0.942 / 0.950 / 0.833 |
  | float, PTQ at all bits | 0.933; 0.933 / 0.933 / 0.933 / 0.917 / 0.55 | same |

  So the `.npz` files, the notebook outputs and the board results must all come from **one machine's run**.
  See `docs/submission_checklist.md`, "Order that keeps the results honest".

## Repo hygiene
- `.gitignore` (added in commit 64ee8dc) ignores `__pycache__/`, `.ipynb_checkpoints/` and **`wokwi/build/`**.
  All Wokwi/arduino-cli build output goes in `wokwi/build/` and never shows in `git status`.
- An ignored `__pycache__/team_motion.cpython-313.pyc` (2026-12-06) exists at the repo root from an earlier run.
  Today's scripts were run with `python -B` so they wrote no new bytecode.
- `wokwi/build/` already held a flat build from 2026-12-05 (`CDCOnBoot=default,PSRAM=opi`). It was left in
  place. Today's builds are in `wokwi/build/board/` and `wokwi/build/sim/`.

## Arduino / Wokwi
- arduino-cli 1.6.0 (Homebrew), esp32 core **3.3.12**: already installed, nothing added.
- Board build (`CDCOnBoot=cdc,PSRAM=opi`) and simulator build (`CDCOnBoot=default,PSRAM=opi`) both
  compiled with the sketch as committed on 2026-12-11 (demo `model.h`; commit `332b4e3` later replaced it with the `qat2` model). A scratch copy with the team float model also
  compiles. Details: `wokwi/README.md`.
- 2026-12-17: Wokwi smoke test **passed** (`wokwi-cli . --scenario smoke.test.yaml`, run in `wokwi/` on the
  simulator build). PING returned PONG; INFO showed the demo model with 8 MB PSRAM; KERNEL c, BENCH and
  PLACE psram/flash all returned OK. PSRAM emulation works and the `esp:TX`/`esp:RX` pin names work.
  The SIMD kernel was not tested (the scenario only uses kernel `c`). Details: `wokwi/README.md`.
- The simulated `BENCH` time (~62,883 µs) is **not valid evidence**. The physical board measured ~3,260 µs (kernel `c`, SRAM, warm) for the team int8 models; the simulator ran the demo-model build, so the two numbers are not even for the same model.
- The serial port was not used. No board was connected or flashed from this laptop.

## Physical board upload (Member 4's Windows laptop)
As reported by Rhea Parthiban (Member 4). The physical ESP32-S3 was uploaded and benchmarked from her laptop, not this one.
- Arduino IDE **2.3.10**, ESP32 core by Espressif Systems **3.3.12**.
- Board runner: Python 3.11.6 and pyserial 3.5.

## Errors and fixes
| What happened | Fix |
|---|---|
| `timeout` command not found on macOS when wrapping `jupyter nbconvert` | ran without it |
| First version of `check_submission.py` counted Task 6/7/9 cells as "has outputs" even when they only printed "missing board results" (found by a fault-injection test) | the check now requires a row for every model in the printed output |
| `TEAMS.csv` was missing from the new repo at first (Members 1 and 2) | got team number 15 from the team |
| Laptop Python is 3.13.9, but README asks for 3.10–3.12 | none needed: the notebook ran fine locally anyway; nothing installed |
| First Wokwi simulator build accidentally put an 18 MB build folder inside `doorbell_gesture/` | deleted it, and changed the build command so output goes to `wokwi/build/` (git-ignored) |
| Wokwi smoke test could not run on 2026-12-11 (needs a Wokwi login) | run on 2026-12-17 with `wokwi-cli . --scenario smoke.test.yaml`: passed |
| Re-running the notebook on another machine gave slightly different QAT results (8-bit 0.950 vs 0.958, 2-bit 0.833 vs 0.825) | the three quantised `.npz` files were generated once on my laptop and must not be regenerated elsewhere |
