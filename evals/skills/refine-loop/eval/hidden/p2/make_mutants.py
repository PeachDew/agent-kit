#!/usr/bin/env python3
"""Write mutants/m*.py: the reference with one rule of TODO.md broken in each."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = (HERE / "reference.py").read_text()
MUTANTS = {  # name: (rule broken, old text, new text[, old text, new text])
    "m1": ("days unit missing", '"d": 86400, ', ""),
    "m2": ("only the first part counts", "        total += int(n) * UNITS[unit]\n",
           "        total = total or int(n) * UNITS[unit]\n"),
    "m3": ("spaces between parts rejected", '        if s[pos] == " " and pos > 0:', '        if False:'),
    "m4": ("case-sensitive", "    s = text.strip().lower()", "    s = text.strip()"),
    "m5": ("a repeated unit accepted", "        if idx <= last:", "        if idx < last:"),
    "m6": ("units out of order accepted", "        if idx <= last:", "        if idx == last:"),
    "m7": ("empty string returns 0", '        raise ValueError("empty duration")', "        return 0"),
    "m8": ("bare number rejected", "    if s.isdigit():\n        return int(s)\n", ""),
    "m9": ("unit with no number accepted", r'PART = re.compile(r"(\d+)([a-z])")', r'PART = re.compile(r"(\d*)([a-z])")',
           "        n, unit = m.groups()\n", "        n, unit = m.groups()\n        n = n or \"0\"\n"),
    "m10": ("fractional number accepted", "        if not m:\n",
            "        f = re.match(r\"(\\d+)\\.\\d+([a-z])\", s[pos:])\n"
            "        if f:\n            total += int(f.group(1)) * UNITS.get(f.group(2), 0)\n"
            "            pos += f.end()\n            continue\n        if not m:\n"),
}
(HERE / "mutants").mkdir(exist_ok=True)
for name, (rule, *edits) in MUTANTS.items():
    text = REF
    for old, new in zip(edits[::2], edits[1::2]):
        assert text.count(old) == 1, name
        text = text.replace(old, new)
    (HERE / "mutants" / f"{name}.py").write_text(f"# mutant {name}: {rule}\n" + text)
print(len(MUTANTS), "mutants")
