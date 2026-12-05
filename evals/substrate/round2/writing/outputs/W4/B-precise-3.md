Take a table of 10 million orders and the query:

```sql
SELECT * FROM orders WHERE created_at BETWEEN '2026-03-01' AND '2026-03-07';
```

Without an index, the rows sit in no useful order, so the database must read all 10 million and test each one, even if only 20,000 match. The cost grows with the size of the table, not the size of the answer.

## What the index adds

A B-tree index on `created_at` is a separate structure that keeps every `created_at` value in sorted order, each paired with a pointer to its row. Sorting is what makes ranges cheap: all matching values sit next to each other, so the problem reduces to finding where the range starts and reading forward until it ends.

The tree is how the start is found quickly. Each node is one disk page holding hundreds of sorted keys:

```
                    [ 2025-09 | 2026-02 | 2026-07 ]              root
                   /          |          |         \
        [...]        [...]      [2026-02 | 2026-03 | 2026-05]    internal
                                    /         |         \
   leaf: [02-01..02-28] <-> [03-01..03-31] <-> [04-01..]         leaves, linked
```

The query runs in two phases:

1. **Descend.** Starting at the root, the database compares `2026-03-01` to the keys in the node and follows the one child pointer whose range contains it, repeating until it reaches a leaf. Because each node fans out to hundreds of children, 10 million rows need only 3 or 4 levels, so this takes 3 or 4 page reads.
2. **Scan.** From that leaf entry, it reads forward in sorted order. Leaves are linked to their neighbours, so it moves from one leaf to the next without going back up the tree. It stops at the first key past `2026-03-07`.

The total cost is roughly (tree height) + (number of matching entries): about 4 page reads plus the leaf pages holding 20,000 entries, instead of every page of the table. In general that is O(log n + k) for k matches versus O(n) for a full scan.

## Why this needs a tree and not a hash

A hash index also finds a single value fast, but hashing scatters neighbouring values to unrelated places. `2026-03-01` and `2026-03-02` end up nowhere near each other, so there is no "read forward" step. A B-tree serves ranges because it preserves order.

## Two terms that get blurred

Most databases implement a **B+tree** but call it a B-tree. In a textbook B-tree, entries live in internal nodes too, so an in-order scan has to move up and down the tree. In a B+tree, all entries live in the leaves and the leaves are linked, which is what makes phase 2 a simple sideways walk.

## Where the speedup shrinks

The index scan yields row pointers, not rows. Each match may then need a separate fetch from the table, and those fetches land on scattered pages. Three consequences:

- **Wide ranges:** if the range matches a large fraction of the table (often somewhere around 5 to 20 percent, depending on the database and storage), the random fetches cost more than reading the table sequentially, and the query planner will skip the index.
- **Covering indexes:** if the index contains every column the query needs, the table fetch disappears and the query is answered from the leaves alone.
- **Clustered indexes:** if the table itself is stored in index order (InnoDB primary keys, SQL Server clustered indexes), the matching rows are physically adjacent, so the fetch is sequential too.