Take a query like `SELECT * FROM orders WHERE amount BETWEEN 100 AND 200` on a table of 10 million rows.

**Without an index**, rows sit in no useful order, so the database must read all 10 million and test each one, even if only 500 match.

**With a B-tree index on `amount`**, the database does two things:

1. **Seek to the start of the range.** The index is a sorted tree. Each node holds many keys (often hundreds) that split the key space into sub-ranges, each with a pointer to a child node.

   ```
                    [ 500 | 1000 ]                    root
                   /       |       \
        [ 90 | 250 ]   [ 700 | 850 ]   [ ... ]        internal
        /     |     \
   [..85] [90..240] [250..490]                        leaves (sorted)
            ^
        seek lands here, at the first key >= 100
   ```

   To find 100, the database reads the root, picks the child whose range contains 100, and repeats until it reaches a leaf. Because each node fans out to hundreds of children, the tree is shallow: 10 million keys fit in about 3 or 4 levels. So the seek costs 3 or 4 page reads instead of a full scan.

2. **Scan forward until the range ends.** The leaves store keys in sorted order, and each leaf links to the next one. From the entry for 100, the database walks rightward through the leaves, emitting each entry, and stops at the first key above 200. It never touches anything outside the range.

The total cost is roughly (tree height) + (number of matching entries), instead of (number of rows in the table). In big-O terms, that is O(log n + k) versus O(n), where k is the number of matches.

**Why sortedness matters for ranges.** A hash index can also find a single value quickly, but it scatters keys, so values 100, 101, and 102 land in unrelated places and a range query gets no help. The B-tree keeps neighbouring values physically adjacent, so a range becomes one seek plus a sequential read.

**B-tree versus B+ tree.** What most databases (PostgreSQL, MySQL's InnoDB, SQLite) call a "B-tree index" is technically a B+ tree. In a classic B-tree, entries live in internal nodes as well as leaves, so a range scan must move up and down the tree. In a B+ tree, all entries live in the leaves and the leaves are chained together, which is what makes step 2 a simple walk along the bottom level.

**Where the speedup shrinks.** The index entries usually point to rows stored elsewhere, so each match can cost an extra read to fetch the row. If the range covers a large fraction of the table (say 30% of rows), those scattered fetches can cost more than reading the whole table sequentially, and the query planner will skip the index. There are two exceptions:

- **Covering index:** the index contains every column the query needs, so no row fetches happen.
- **Clustered index:** the table itself is stored in index order, so the matching rows are adjacent on disk.