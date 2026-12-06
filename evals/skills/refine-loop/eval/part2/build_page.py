#!/usr/bin/env python3
"""Fill page.template.html with the prepared pairs (texts only, no source labels) -> rating-page.html."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
pairs = [{k: p[k] for k in ("id", "a", "b", "words_a", "words_b")}
         for p in json.loads((HERE / "prefilled.json").read_text())]
data = json.dumps(pairs, ensure_ascii=False).replace("<", "\\u003c")
(HERE / "rating-page.html").write_text((HERE / "page.template.html").read_text().replace("__PAIRS__", data))
