A B-tree index speeds up a range query by replacing a scan of the whole table with one logarithmic descent to the start of the range, followed by a sequential walk over only the entries that match.

**The structure that makes this possible.** A B-tree (in most databases, strictly a B+tree) keeps the indexed keys in sorted order. Each node is one disk page holding hundreds of keys, so the tree is very shallow: three or four levels cover hundreds of millions of rows. Internal nodes hold separator keys that direct the search, and leaf nodes hold the keys themselves, each with a pointer to its row (or the row itself, in a clustered index). The leaves are linked to their neighbours in key order.

**How a range query uses it.** For `WHERE price BETWEEN 100 AND 200`:

1. **Seek the lower bound.** Starting at the root, the engine does a binary search within each node to pick the child whose key range contains 100, and repeats down to a leaf. This costs one page read per level, O(log n) in total, and the upper levels are almost always cached in memory.
2. **Scan forward along the leaves.** From that position it reads entries in order, following the sibling links from leaf to leaf, with no need to go back up the tree.
3. **Stop at the upper bound.** Because the keys are sorted, the first key greater than 200 proves there are no further matches, so the scan ends.

The total cost is O(log n + k), where k is the number of matching entries, against O(n) for a full table scan. The matching entries are also physically adjacent in the leaves, so the scan is mostly sequential I/O, and the results come out already sorted by the key, which can make a separate sort for `ORDER BY` unnecessary.

A hash index cannot do this: hashing destroys key order, so it supports equality lookups only.

**Where the benefit shrinks.**

- **Low selectivity.** In a non-clustered index, each matching entry points to a row somewhere in the table, and fetching those rows is random I/O. If the range covers a large share of the table (the threshold is often somewhere around 5 to 20 percent, depending on the engine and storage), the planner will choose a full scan because it is cheaper. A clustered or covering index avoids the row fetches and stays efficient for much wider ranges.
- **Composite index column order.** An index on `(a, b)` is sorted by `a` first, so a range on `b` alone is not contiguous in the index and cannot use the seek-then-scan pattern. A range on the leading column, or equality on `a` plus a range on `b`, can.
- **Expressions on the column.** `WHERE YEAR(created_at) = 2026` hides the column's sort order from the index. Rewriting it as `created_at >= '2026-01-01' AND created_at < '2027-01-01'` restores the range scan.