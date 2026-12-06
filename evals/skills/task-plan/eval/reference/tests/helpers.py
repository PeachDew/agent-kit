"""Shared helpers: a temporary ledger file and a CLI runner that captures output."""
import contextlib
import io
import os
import tempfile

from ledger.cli import main


class LedgerDir:
    """A temporary directory holding the ledger file; use as a context manager."""

    def __enter__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._tmp.name, "ledger.json")
        return self

    def __exit__(self, *exc):
        self._tmp.cleanup()


def run(path, *args):
    """Run the CLI on the ledger at `path`; return (exit status, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(["--file", path, *args])
    return code, out.getvalue(), err.getvalue()
