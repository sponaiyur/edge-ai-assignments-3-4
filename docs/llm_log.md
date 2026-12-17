# LLM log: Team 15 (TEMPLATE: to be filled by each member)

README §4.2 asks for: **what you asked, what it said, and where it was wrong.**
Each member adds their own rows. Nothing below has been filled in on anyone's behalf.
Paste prompts and answers as they really were (shortened is fine), and say plainly where the LLM was wrong.

| # | Date | Member | Tool / model | Task | What we asked | What it said (short) | Where it was wrong / what we checked | Did we use it? |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-11 | Anushka Sharan (Member 1, also covered Member 2) | Claude Code (Anthropic) | Task 7/8 prediction | Record predictions for Task 7 and 8 (placement across flash/SRAM/PSRAM warm and cold, cache effects, ESP-NN `ansi` and `simd` speed-ups, 2-bit agreement) before any board results existed, using the firmware settings it read from the sketch build. | Predictions P7.1–P7.7 and P8.1–P8.6 in `docs/task7_8_predictions.md`. An earlier version made on 5 Dec was removed when I switched roles; this one was recorded on 11 Dec, before any results existed. | 4 right, 1 wrong (P8.2), 7 partly right, 1 checked against the .npz files (P8.6); see Actual and Right? columns in docs/task7_8_predictions.md | Yes: recorded in `docs/task7_8_predictions.md` |
| 2 | 2026-12-05 to 2026-12-17 | Anushka Sharan (Member 1, also covered Member 2) | Claude (claude.ai chat, Anthropic) | Planning the Member 1 and 2 work | Plan the Member 1 and 2 work and write the prompts I gave Claude Code. | Gave step-by-step plans, prompts and review advice. | It cited the suggested folder layout as README §5; it is actually `docs/task_split.md` §5. It also told me to copy a 4-cell scratch notebook over the real 37-cell notebook, which would have deleted Tasks 3–9. | Partly: Claude Code refused the notebook overwrite, and we copied only the outputs into the matching cells instead |
| 3 | 2026-12-05 to 2026-12-17 | Anushka Sharan (Member 1, also covered Member 2) | Claude Code (Anthropic) | Repo setup, Wokwi compile builds, docs, `scripts/check_submission.py`, notebook through Task 2, quantised `.npz` | Repo setup, Wokwi compile builds, docs, `scripts/check_submission.py`, running the notebook through Task 2 and generating the quantised `.npz` files. | Built and ran those files and reported results. | Its first Wokwi build put an 18 MB build folder inside doorbell_gesture/ (caught and fixed, see setup_log.md). Its first checker had two bugs that its own fault-injection tests exposed (fixed). | Yes |

Reminders:
- The **Task 7/8 prediction** the README asks for is recorded in `docs/task7_8_predictions.md`. Whoever
  ran it fills the tool/prompt fields there and adds a row here. After the board runs, note which predictions were wrong.
- The `fake_quant` docstring says "Ask an LLM why this one line does both jobs". If someone did, log it.
- `docs/member1-handoff.md` says AI assistance was used for Member 1's checks and wording. Member 1 to add
  those rows.

## Where the LLM was wrong (summary for the report)
- Claude (claude.ai chat) cited the suggested folder layout as README §5; it is actually `docs/task_split.md` §5.
- Claude (claude.ai chat) told me to copy a 4-cell scratch notebook over the real 37-cell notebook, which would
  have deleted Tasks 3–9. Claude Code refused, and we copied only the outputs into the matching cells instead.
