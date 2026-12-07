# Member 1 handoff ? Team 15

Tasks 1 and 2 use the existing executed notebook, gesture plot and float checkpoint on the Assignment 3?4 main branch. The ZIP and clone match for those source artifacts. The archive does not contain TEAMS.csv. TEAM=15 is already set in the notebook and matches the previous assignment team.

- Data: 600 training and 120 held-out test windows, balanced across six classes. Each window is 100 samples by six int16 channels at 50 Hz. Use the training normalization for both partitions.
- Gesture evidence: gestures.png and the Task 1 notebook output. The notes in the notebook describe the plotted examples.
- Float baseline: model_float.npz, SHA-256 `c5bd819d3fb7cde0a6f611e1e7ce665bca3d5f63b02980a6a66d2ad8a03a7bca`. Independent NumPy inference reproduced 112/120 held-out correct. Saved means and standard deviations exactly matched the 600 training windows. Keep this checkpoint, split and normalization fixed for PTQ comparisons.
- Reproduction: execute the notebook through Task 2 for the supplied training. Its float export is in Task 6; the existing model_float.npz is already usable at handoff.
- Board check: the serial port listing was empty on this machine. No demo firmware was uploaded or measured.

AI assistance checked the existing dataset and checkpoint, ran the NumPy verification, and drafted the notebook observations and this handoff. Review the wording in your own words for submission.
