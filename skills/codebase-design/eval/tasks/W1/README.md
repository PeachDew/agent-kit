# trainer-utils

Training runs here are long and sometimes get interrupted. `checkpoints.py` lets a run save its state as it goes and pick up from the newest save after a restart.

A training state has three parts:

- weights: a dict mapping parameter names to lists of floats
- step: the training step number, a non-negative int
- optimizer state: a dict of JSON-compatible values (numbers, strings, lists, dicts)

## Required behaviour

- `save(directory, weights, step, optimizer_state, keep=3)` saves the state for `step` under `directory`.
- After each save, only the `keep` newest checkpoints (the highest step numbers) remain under `directory`; older ones are removed.
- `load_latest(directory)` returns the weights, the step and the optimizer state of the checkpoint with the highest step, equal to what was saved.
- Checkpoints outlive the process: a new process calling `load_latest` on the same directory gets the saved state back.
- Python standard library only.
