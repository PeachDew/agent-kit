"""Reading and writing the ledger file.

The file is JSON: {"version": 2, "expenses": [<expense dict>, ...]}. Version 1 files,
whose expenses have no category, are still read.
"""
import json
import os
import tempfile

from ledger.models import Expense

FORMAT_VERSION = 2
READABLE_VERSIONS = (1, 2)


def load(path: str) -> list[Expense]:
    """All expenses in the file, in file order. A missing file is an empty ledger."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("version") not in READABLE_VERSIONS:
        raise ValueError(f"unsupported ledger version: {data.get('version')!r}")
    return [Expense.from_dict(item) for item in data["expenses"]]


def save(path: str, expenses: list[Expense]) -> None:
    """Write the ledger atomically: a crash never leaves a half-written file."""
    data = {"version": FORMAT_VERSION, "expenses": [e.to_dict() for e in expenses]}
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".ledger-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def next_id(expenses: list[Expense]) -> int:
    return max((e.id for e in expenses), default=0) + 1
