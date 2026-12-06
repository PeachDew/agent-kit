```python
def save(directory, weights, step, optimizer_state, keep=3) -> None:
    """Save and prune."""

def load_latest(directory) -> Checkpoint:
    """Newest checkpoint."""
```

**Alternatives:**

- Return `None` instead of raising `FileNotFoundError` when the directory is empty.
- Return a plain tuple instead of a NamedTuple.
