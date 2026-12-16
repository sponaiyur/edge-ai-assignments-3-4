# Setup log: Member 2 laptop (macOS), 2026-12-11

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
  the repo in a temp folder. No errors. Tasks 6–9 cells only print "missing board results" because no
  `results_*.json` exist.
- Python 3.13.9 caused no problem.
- `model_float.npz` produced by the run is **byte-identical** to the committed one
  (sha256 `c5bd819d3fb7cde0a6f611e1e7ce665bca3d5f63b02980a6a66d2ad8a03a7bca`).
- The two local runs gave identical ptq2 and qat2 files (same sha256), so on one machine the notebook is deterministic.
- **But the result differs from the committed notebook outputs** (made on another member's machine):

  | | committed outputs | this laptop |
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
  compile with the committed sketch (demo `model.h`). A scratch copy with the team float model also
  compiles. Details: `wokwi/README.md`.
- No `wokwi-cli` and no Wokwi login: the simulator smoke test has **not** been run.
- The serial port was not used. No board was connected or flashed from this laptop.

## Errors and fixes
| What happened | Fix |
|---|---|
| `timeout` command not found on macOS when wrapping `jupyter nbconvert` | ran without it |
| First version of `check_submission.py` counted Task 6/7/9 cells as "has outputs" even when they only printed "missing board results" (found by a fault-injection test) | the check now requires a row for every model in the printed output |
