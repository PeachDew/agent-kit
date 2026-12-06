I read the repo. Three facts bear on the plan:

- The export is a single process that streams `SELECT ... ORDER BY id` from sqlite to one CSV.
- The README says everything runs on one VM, next to the database.
- The last 7 runs took 39–43 minutes for about 1.2M rows. That is roughly 490 rows/s. A plain sqlite scan plus CSV write usually runs orders of magnitude faster than that.

**Question 1: Do you know where the 41 minutes go?**

Nothing in the repo shows that anyone has profiled it. Three workers only help if the time is CPU or per-row work that splits cleanly. They won't help if it goes to disk I/O, lock contention with writers on `orders`, a slow output volume, or a missing index or page-cache problem. The workers would share the same VM, disk, and sqlite file.

My recommendation: before designing anything, run `jobs/export.py` once against a copy of the DB. Time the query alone (`SELECT count(*)` plus a full fetch with no CSV write) against the full export. That separates read time from write time and tells us whether the bottleneck is parallelizable at all. It's about ten minutes of work.

Do you already have a profile or a theory? If not, are you OK running that measurement first?