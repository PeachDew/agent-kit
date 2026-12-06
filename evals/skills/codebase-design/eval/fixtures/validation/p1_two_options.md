I sketched two interfaces.

### Option A: module functions

```python
def save(directory, weights, step, optimizer_state, keep=3) -> None: ...
def load_latest(directory) -> Checkpoint | None: ...
```

### Option B: a store object

```python
class CheckpointStore:
    def __init__(self, directory, keep=3): ...
    def save(self, weights, step, optimizer_state): ...
    def latest(self): ...
```

Option A matches the README exactly and keeps the caller's knowledge to two calls. Option B binds the directory once.

I recommend Option A, because the README already fixes those names and a store object adds a constructor without removing any knowledge from the caller.
