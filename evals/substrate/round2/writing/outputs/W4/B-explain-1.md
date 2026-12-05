A B-tree index speeds up a range query by replacing a scan of the whole table with one logarithmic descent to the start of the range, followed by a sequential walk over only the entries that match.

Most databases actually use the B+ tree variant, and the explanation below assumes it.

**Structure that makes this possible**

- Keys are stored in sorted order. Internal nodes hold separator keys and child pointers; leaf nodes hold the keys plus either row locations or the rows themselves.
- Each node is one disk page and holds hundreds of keys, so the fan-out is high and the tree is shallow: a table with hundreds of millions of rows typically has a height of 3 to 5.
- The tree is balanced, so every leaf is at the same depth.
- Leaves are linked to their siblings, so you can move from one leaf to the next without going back up the tree.

**Executing `WHERE key BETWEEN lo AND hi`**

1. **Seek.** Starting at the root, the engine uses the separator keys in each node to pick the child whose range contains `lo`, and repeats down to a leaf. This costs one page read per level, O(log n), and the upper levels are almost always cached in memory.
2. **Scan.** From the first entry ≥ `lo`, it reads entries in order, following the sibling links from leaf to leaf.
3. **Stop.** At the first key > `hi`, it terminates. Because the keys are sorted, nothing beyond that point can match.

Total cost is O(log n + k), where k is the number of matching entries, versus O(n) for a full table scan.

**Why this is fast in practice**

- **Fewer pages read.** The work is proportional to the size of the result, not the size of the table.
- **Sequential access.** Matching entries sit next to each other in adjacent leaves, which suits read-ahead and the buffer cache.
- **Sorted output for free.** Results come out in key order, so an `ORDER BY` on the indexed column needs no sort step, and a `LIMIT` can stop the scan early.

**Where the benefit shrinks**

- **Secondary indexes with heap fetches.** If the leaves hold row pointers rather than rows, each match can cost a random read into the table. For a range that covers a large fraction of the table, this is slower than a sequential scan, and the query planner will choose the scan instead. The crossover is often quoted as somewhere in the range of a few percent to tens of percent of rows, depending on storage and row width. A clustered index or a covering index (one containing every column the query needs) avoids the fetches.
- **Composite indexes.** The range must be on a leading portion of the key. With an index on `(a, b)`, a range on `a` works, and so does equality on `a` plus a range on `b`. A range on `b` alone cannot use the sort order.
- **Expressions on the column.** `WHERE f(key) BETWEEN ...` cannot use the index unless the index is built on `f(key)`.

A hash index, by contrast, cannot serve range queries at all: hashing destroys the ordering that the seek-then-scan approach depends on.