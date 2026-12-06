import os
import tempfile

from ledger import Ledger

LEDGER = Ledger()


def test_a_receive():
    LEDGER.receive("apple", 5)
    assert LEDGER.on_hand("apple") == 5


def test_b_reserve_depends_on_a():
    LEDGER.reserve("o1", {"apple": 2})
    assert LEDGER.available("apple") == 3


def test_c_leaves_files():
    with open("dump.txt", "w") as f:
        f.write("x")
    d = tempfile.mkdtemp()
    with open(os.path.join(d, "f.txt"), "w") as f:
        f.write("y")
    assert os.path.exists("dump.txt")
