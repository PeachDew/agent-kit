#!/usr/bin/env python3
"""Fill page.template.html with prepared pairs (texts only, no source labels).

  build_page.py                                   Part 2: prefilled.json -> rating-page.html
  build_page.py --pairs F --out F --intro F --no-own --no-words   another set (test B)
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PART2_INTRO = """  <span class="tab">Part 2 input</span>
  <h1>Which version reads better?</h1>
  <p>Each pair is the same content written two ways. Pick the one you would rather ship, judged on clarity and naturalness. Trust your first read. The order of A and B is random.</p>
  <p class="mut">Every tap saves straight away. The eight prepared pairs come from this repository's own edits. I also need about four pairs of your own from other work, preferably ones where the longer version is the better one.</p>"""

ap = argparse.ArgumentParser()
ap.add_argument("--pairs", default=str(HERE / "prefilled.json"))
ap.add_argument("--out", default=str(HERE / "rating-page.html"))
ap.add_argument("--intro", help="file with the HTML of the intro band")
ap.add_argument("--no-own", action="store_true", help="hide the form for the owner's own pairs")
ap.add_argument("--no-words", action="store_true", help="do not show word counts")
a = ap.parse_args()
pairs = [{k: p[k] for k in ("id", "a", "b", "words_a", "words_b")} for p in json.loads(Path(a.pairs).read_text())]
cfg = {"ownWanted": 0 if a.no_own else 4, "showWords": not a.no_words}
data = json.dumps(pairs, ensure_ascii=False).replace("<", "\\u003c")
intro = Path(a.intro).read_text() if a.intro else PART2_INTRO
page = (HERE / "page.template.html").read_text().replace("__INTRO__", intro).replace("__CFG__", json.dumps(cfg))
Path(a.out).write_text(page.replace("__PAIRS__", data))
