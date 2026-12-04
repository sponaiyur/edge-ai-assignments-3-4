# Edge AI Assignments 3 & 4 — Team Role Split

**Project:** The Doorbell That Reads Your Hand  
**Course:** AI255TBD Edge AI — Module 3 (Quantised Model Deployment) and Module 4 (Motion Model and Hardware Analysis)  
**Team size:** 4 members  
**Submission deadline:** Sunday, 13 December 2026, 11:59 PM

## 1. Project objective

The team will build and evaluate a six-class gesture-recognition model for deployment on the ESP32-S3-DevKitC-1. The experiment follows one model through the complete deployment pipeline:

1. Explore the supplied motion data and establish a floating-point baseline.
2. Implement quantisation and compare post-training quantisation (PTQ) with quantisation-aware training (QAT).
3. Export selected models and validate them on the ESP32-S3.
4. Investigate memory placement and inference-kernel performance.
5. Make a deployment recommendation based on accuracy, model size, latency and hardware constraints.

The supplied dataset is synthetic. The objective is not to chase the highest possible accuracy; it is to understand how model values and execution change from floating point, to quantised integers, to the target hardware.

## 2. Four-member responsibility split

The allocation below establishes one primary owner for each major workstream. Members should still understand the complete pipeline, since any team member may be asked to explain any part of the experiment.

| Member | Primary ownership | Tasks | Expected outputs |
|---|---|---|---|
| **Member 1 — Data and baseline** | Dataset exploration and floating-point model baseline | Tasks 1–2 | Gesture visualisation, observations on the six classes, baseline evaluation and recorded model metrics |
| **Member 2 — Validation and project coordination** | Simulation checks, reproducibility, documentation coordination and demo preparation | Supporting Tasks 6–9; report and submission coordination | Wokwi validation notes, organised experiment artefacts, report integration checklist, LLM log and video coordination |
| **Member 3 — Quantisation and model experiments** | Quantiser implementation, PTQ experiments and QAT | Tasks 3–5 | Completed quantisation TODOs, integer-only forward pass, PTQ results at 8/6/4/3/2 bits, QAT results and comparison plot; exported model files handed to deployment |
| **Member 4 — Physical deployment and hardware analysis** | ESP32-S3 deployment, memory-placement experiments, kernel benchmarking and final hardware verdict | Tasks 6–9 | Four board result JSON files, deployment validation, placement and kernel measurements, hardware-analysis tables and deployment recommendation |

### Member 1 — Data and baseline

**Owns:**
- Set the notebook's `TEAM` value to the team's assigned number.
- Inspect the supplied `team_motion.py` data and understand the window shape, channels and gesture labels.
- Complete Task 1: plot one window for each gesture and describe the observed motion patterns.
- Complete Task 2: train/evaluate the supplied floating-point MLP and record baseline performance.
- Preserve the baseline model and outputs for later comparison.

**Handoff to Member 3:**
- Confirmed dataset/team configuration.
- Baseline model metrics and relevant notebook outputs.
- Gesture plot and observations.

### Member 2 — Validation and project coordination

**Owns:**
- Set up and maintain the Wokwi pre-validation workspace for the ESP32-S3 sketch.
- Check that the firmware can be compiled and that model-header integration and serial interaction can be exercised in the simulator, where supported.
- Record simulation setup, limitations, errors and fixes.
- Keep the repository organised: ensure notebooks, model files, board result JSON files and the final sketch are collected in the expected locations.
- Coordinate report assembly, the LLM interaction log, the contribution summary and the 3–5 minute demonstration video.
- Track outstanding deliverables and check that the final submission package is complete.

**Scope note:** Wokwi is a pre-validation aid, not a substitute for physical ESP32-S3 measurements. Simulator timing must not be treated as evidence for actual flash/SRAM/PSRAM latency or physical SIMD performance. Member 4 remains the primary owner of physical-board measurements.

### Member 3 — Quantisation and model experiments

**Owns:**
- Complete the quantiser TODOs in the notebook:
  - Symmetric per-tensor weight quantisation.
  - Activation-range calibration.
  - Integer bias representation and integer-only forward inference.
- Validate the 8-bit quantised implementation against the floating-point model before proceeding to lower bit widths.
- Run PTQ experiments at 8, 6, 4, 3 and 2 bits.
- Implement fake quantisation with the straight-through estimator (STE).
- Run QAT and compare PTQ and QAT performance across bit widths.
- Produce the PTQ-versus-QAT plot and record the experiment settings and results.
- Save and hand off the required model artefacts for deployment.

**Handoff to Member 4:**
- The four deployment models: `float`, `ptq8`, `ptq2` and `qat2`.
- The corresponding `.npz` files and any export-ready artefacts.
- Software-side predictions or evaluation outputs needed to compare against board results.
- A clear record of the model version/configuration used for each export.

### Member 4 — Physical deployment and hardware analysis

**Owns:**
- Complete Task 6 deployment on the physical ESP32-S3-DevKitC-1.
- Export and upload each required model using the supplied workflow.
- Confirm the board's active model using `INFO`.
- Run `run_on_board.py` for all four deployment models and preserve the resulting `results_*.json` files.
- Check that board predictions agree with the software `int_forward` implementation for the applicable kernel.
- Complete Task 7: measure model placement in flash, internal SRAM and PSRAM, including warm and cold runs as supported by the starter code.
- Complete Task 8: compare the plain C, ESP-NN ANSI and ESP-NN SIMD kernels for int8 models.
- Complete Task 9's hardware comparison and lead the final deployment recommendation.

**Handoff to the team:**
- Four verified board result JSON files.
- Model identity and upload notes for each run.
- Memory-placement and kernel timing measurements.
- Hardware comparison table and evidence supporting the final deployment recommendation.

## 3. Task ownership and dependencies

| Assignment task | Primary owner | Required input / dependency |
|---|---|---|
| 1. Sensor-data visualisation | Member 1 | Team-specific `team_motion.py` |
| 2. Float model baseline | Member 1 | Notebook and team-specific data |
| 3. Quantiser implementation | Member 3 | Baseline and dataset configuration from Member 1 |
| 4. PTQ at multiple bit widths | Member 3 | Correct and validated quantiser |
| 5. QAT and PTQ/QAT comparison | Member 3 | Working fake quantisation and STE implementation |
| 6. Export and board deployment | Member 4 | Four agreed model artefacts from Member 3 |
| 7. Memory placement analysis | Member 4 | Working physical-board deployment |
| 8. Kernel benchmarking | Member 4 | Working int8 deployment and supported kernels |
| 9. Final deployment verdict | Member 4 leads; all members contribute | Model metrics, board results and experiment comparisons |

Member 2 supports validation and coordination across the workflow.

## 4. Handoff rules

To avoid integration problems, use explicit handoffs rather than passing around unlabelled files.

1. **Member 1 → Member 3:** Confirm the team number, dataset configuration, baseline metrics and gesture visualisation.
2. **Member 3 → Member 4:** Hand over the four named deployment models, their `.npz` files and the corresponding software-side evaluation results.
3. **Member 4 → All members:** Share the four `results_*.json` files and the hardware measurements used in the final comparison.
4. **Member 2 → All members:** Maintain the submission checklist and consolidate the report/video artefacts.

If a model is retrained or changed after board measurements have been collected, the affected model must be exported and measured again. Do not combine results from different model versions.

## 5. Experiment and repository discipline

- Use the team's assigned number in the notebook; do not use another team's dataset configuration.
- Preserve the original starter files. Make changes only where required by the assignment.
- Keep the notebook outputs and experiment settings reproducible.
- Do not overwrite model artefacts without recording which version was measured.
- Preserve all four `.npz` model files and all four `results_*.json` files.
- Record board errors, attempted fixes and what was learned from them.
- Record predictions before inspecting the relevant Task 7 and Task 8 measurements, as requested in the assignment.
- Treat Wokwi as a pre-validation environment. Physical-board results must come from the actual ESP32-S3.

Suggested repository organisation:

```text
docs/
└── task_split.md

doorbell_gesture.ipynb
team_motion.py
export_model.py
board_link.py
run_on_board.py

doorbell_gesture/
├── doorbell_gesture.ino
└── mlp.h

models/
├── float.npz
├── ptq8.npz
├── ptq2.npz
└── qat2.npz

results/
├── results_float.json
├── results_ptq8.json
├── results_ptq2.json
└── results_qat2.json
```

The `models/` and `results/` directories are suggested organisation; retain the filenames and paths required by the supplied scripts.

## 6. Shared understanding and final deliverables

Task ownership does not mean knowledge is restricted to the owner. Every member should be able to explain:

- What a quantisation scale represents.
- Why the assignment uses int32 bias values.
- How the integer-only forward pass relates to the floating-point model.
- What the straight-through estimator does.
- Why cold and warm measurements differ.
- What changes when weights are placed in flash, internal SRAM or PSRAM.
- What SIMD does and why different kernels may not produce perfectly identical answers.

The final submission must include:

1. **A 3–5 minute video:** the physical board running at least `ptq2` and `qat2`, with `INFO` showing each model and `run_on_board.py` completing. Every member must speak for part of the video.
2. **A PDF report:** the required plots and tables, answers to Q1–Q13, line-by-line explanations of the four TODO functions, issues and fixes, an LLM interaction log, and a contribution breakdown.
3. **A GitHub repository link:** the notebook with outputs, four `.npz` models, four `results_*.json` files and the sketch exactly as uploaded to the board.

**Submission deadline: Sunday, 13 December 2026, 11:59 PM.**

---

**Working principle:** each member owns a defined deliverable, but the team owns the complete experiment. The goal is not merely to get the model running; it is to understand and defend the trade-offs involved in deploying it on constrained hardware.
