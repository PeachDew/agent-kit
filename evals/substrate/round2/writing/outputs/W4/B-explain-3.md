A B-tree index speeds up a range query by replacing a scan of the whole table with one tree descent to the start of the range, followed by a sequential walk through only the matching entries.

Most databases use the B+ tree variant, which has three properties that make this work:

- **Sorted keys:** every node holds keys in order, so all values in a range such as `BETWEEN 100 AND 200` sit next to each other in the index.
- **High fan-out and shallow depth:** each node is a disk page holding hundreds of keys, so a table with hundreds of millions of rows needs a tree only 3 or 4 levels deep.
- **Linked leaves:** leaf nodes hold all the keys and are chained together in key order, so the scan moves from one leaf to the next without going back up the tree.

For `WHERE price BETWEEN 100 AND 200`, the query runs in two steps:

1. **Seek:** descend from the root to the leaf containing the first key ≥ 100, choosing the child at each level by binary search within the node. This costs O(log n) comparisons and about one page read per level.
2. **Scan:** read entries in order from that position, following the leaf links, and stop at the first key > 200.

The total cost is O(log n + k), where k is the number of matching entries, against O(n) for a full table scan. The I/O in the leaf scan is mostly sequential, which is cheap.

The speedup has limits:

- **Row fetches:** if the index is a secondary index and the query needs columns it does not contain, each match costs an extra lookup into the table, often a random read. A covering index or a clustered index avoids this.
- **Selectivity:** when the range matches a large share of the table (often quoted as more than roughly 5–20%, depending on the system and storage), those random fetches cost more than a sequential full scan, and the query planner will skip the index.
- **Composite indexes:** an index on `(a, b)` supports a range on `a`, or equality on `a` plus a range on `b`. A range on `b` alone cannot use the seek, because entries are sorted by `a` first.

A hash index, by contrast, cannot serve range queries at all, because hashing destroys key order.