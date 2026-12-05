Take a query like this on a table of 10 million orders:

```sql
SELECT * FROM orders WHERE created_at BETWEEN '2026-03-01' AND '2026-03-07';
```

**The problem.** Table rows are stored in no useful order (typically insertion order). Without an index, the database has to read all 10 million rows and test each one, even if only 20,000 match. The cost depends on the table size, not on the result size.

**What the index is.** A B-tree index is a separate structure that holds every `created_at` value in sorted order, each with a pointer to its row. The sorted entries live in leaf pages, a few hundred per page, and each leaf links to the next one. Above the leaves are levels of branch pages that act as signposts: each entry says "keys below X are in that child page."

```
                  [ Feb 10 | Apr 02 ]                    root
                 /         |         \
   [Jan 05|Jan 20]  [Feb 22|Mar 05|Mar 18]  [Apr 20|...]    branch
                     /     |      |      \
          [Feb 10..] → [Feb 22..] → [Mar 05..] → [Mar 18..]   leaves (linked)
```

Because each page holds hundreds of keys, the tree is very shallow: 10 million entries fit in about 3 or 4 levels.

**How the range query uses it.**

1. **Find the start of the range.** The database starts at the root looking for `Mar 01`. Each page tells it which child to follow, so it reaches the leaf containing the first key ≥ `Mar 01` in 3 or 4 page reads.
2. **Scan along the leaves.** Since the leaves are sorted and linked, all matching keys sit next to each other. The database reads forward, following the leaf-to-leaf links.
3. **Stop at the end of the range.** At the first key past `Mar 07` it stops, because sorted order guarantees that nothing later can match.

The cost is now about (tree height) + (number of matching entries), instead of (total rows). For 20,000 matches, that is a few dozen leaf pages rather than the whole table.

A hash index, by contrast, can find one exact key quickly, but it scatters adjacent keys, so it has no "next key" to walk to. A B-tree works for ranges because it keeps the keys in order.

**B-tree and B+ tree.** The structure above, with all entries in linked leaves, is strictly a B+ tree. In a textbook B-tree, entries also live in the branch pages, so a range scan has to move up and down the tree. Most databases (PostgreSQL, MySQL/InnoDB, SQL Server, Oracle) say "B-tree" but implement the B+ variant, which makes step 2 a simple sideways walk.

**Where the speedup shrinks.** The index gives row pointers, not rows. Each match may need a separate read of the table, and those reads land on scattered pages. If the range covers a large share of the table (very roughly, more than 5–20%, depending on the system and storage), the query planner will choose a full sequential scan because it is cheaper. Two cases avoid the extra reads:

- **Covering index:** the index contains every column the query needs, so the table is never read.
- **Clustered index:** the table itself is stored in key order (as with InnoDB primary keys), so the matching rows are physically next to each other.