#!/usr/bin/env python3
"""Write the hand-picked mutants of each fixture module.

Each mutant is the original module with one behavioural bug, made by one or
more exact text replacements that must each match once. Output:
fixtures/<task>/mutants/<id>.py, overwritten on each run.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent / "fixtures"

MUTANTS = {
    "w1": ("ledger.py", {
        "m01_reserve_exact_available_refused": [("if qty > free:", "if qty >= free:")],
        "m02_partial_reservation_kept_on_failure": [
            ("        for sku in sorted(lines):\n            qty = lines[sku]",
             "        self._holds[order_id] = {}\n        for sku in sorted(lines):\n            qty = lines[sku]"),
            ("                raise InsufficientStock(sku, qty, free)\n        self._holds[order_id] = dict(lines)",
             "                raise InsufficientStock(sku, qty, free)\n            self._holds[order_id][sku] = qty"),
        ],
        "m03_release_keeps_units_held": [
            ('        """Cancel a reservation; its units become available again."""\n        self._pop(order_id)',
             '        """Cancel a reservation; its units become available again."""\n        if order_id not in self._holds:\n            raise UnknownOrder(order_id)'),
        ],
        "m04_commit_leaves_on_hand": [("            self._on_hand[sku] -= qty\n", "            pass\n")],
        "m05_commit_returns_line_count": [("return sum(hold.values())", "return len(hold)")],
        "m06_duplicate_order_overwrites": [
            ("        if order_id in self._holds:\n            raise ValueError(f\"order {order_id!r} already has a reservation\")\n", ""),
        ],
        "m07_zero_quantity_accepted": [("or qty <= 0:", "or qty < 0:")],
        "m08_low_stock_strict_threshold": [("if self.available(s) <= threshold)", "if self.available(s) < threshold)")],
        "m09_low_stock_default_one": [("def low_stock(self, threshold=0):", "def low_stock(self, threshold=1):")],
        "m10_shortage_reports_on_hand": [("raise InsufficientStock(sku, qty, free)", "raise InsufficientStock(sku, qty, self.on_hand(sku))")],
        "m11_receive_overwrites_stock": [("self._on_hand[sku] = self._on_hand.get(sku, 0) + qty", "self._on_hand[sku] = qty")],
        "m12_release_unknown_order_ignored": [
            ('        """Cancel a reservation; its units become available again."""\n        self._pop(order_id)',
             '        """Cancel a reservation; its units become available again."""\n        self._holds.pop(order_id, None)'),
        ],
    }),
    "w2": ("ratelimit.py", {
        "m01_allow_one_fewer": [("if len(hits) + cost > self._limit:", "if len(hits) + cost >= self._limit:")],
        "m02_expiry_boundary_late": [("while hits and hits[0] <= cutoff:", "while hits and hits[0] < cutoff:")],
        "m03_refused_call_recorded": [
            ("        if len(hits) + cost > self._limit:\n            return False\n        hits.extend([now] * cost)\n        return True",
             "        refused = len(hits) + cost > self._limit\n        hits.extend([now] * cost)\n        return not refused"),
        ],
        "m04_keys_share_history": [("hits = self._hits.setdefault(key, deque())", "hits = self._hits.setdefault(None, deque())")],
        "m05_remaining_off_by_one": [("return self._limit - len(self._prune(key, self._clock()))", "return self._limit - len(self._prune(key, self._clock())) - 1")],
        "m06_retry_after_uses_newest_call": [("return hits[0] + self._window - now", "return hits[-1] + self._window - now")],
        "m07_retry_after_full_window": [("return hits[0] + self._window - now", "return float(self._window)")],
        "m08_reset_all_keeps_history": [("            self._hits.clear()\n", "            self._hits.pop(None, None)\n")],
        "m09_cost_ignored": [("hits.extend([now] * cost)", "hits.append(now)")],
        "m10_cost_over_limit_refused_not_raised": [
            ('            raise ValueError(f"cost {cost} exceeds limit {self._limit}")', "            return False"),
        ],
        "m11_zero_limit_accepted": [("or limit < 1:", "or limit < 0:")],
        "m12_retry_after_zero_at_limit": [("if len(hits) < self._limit:", "if len(hits) <= self._limit:")],
    }),
}


def main():
    for task, (module, muts) in MUTANTS.items():
        src = (HERE / task / module).read_text()
        out = HERE / task / "mutants"
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.py"):
            old.unlink()
        for mid, reps in muts.items():
            text = src
            for a, b in reps:
                n = text.count(a)
                if n != 1:
                    raise SystemExit(f"{task}/{mid}: pattern found {n} times: {a!r}")
                text = text.replace(a, b)
            (out / f"{mid}.py").write_text(text)
        print(task, len(muts), "mutants")


if __name__ == "__main__":
    main()
