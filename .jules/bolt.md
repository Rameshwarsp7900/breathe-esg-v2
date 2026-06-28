# Bolt's Performance Journal ⚡

This journal tracks critical performance learnings, anti-patterns, and baseline metrics for the Breathe ESG application.

## 2025-05-15 - Journal Created
**Learning:** Initializing the performance-focused journal.
**Action:** Always document significant findings and measurable improvements here.

## 2026-06-28 - Importance of database-level distinct()
**Learning:** Removing `.distinct()` from `values_list` queries on large tables (like `EmissionRecord`) causes the database to return all rows, leading to high network overhead and memory usage in Python even if a `set()` is used later.
**Action:** Always use `.distinct()` in QuerySets when retrieving unique values from large datasets to ensure filtering happens at the database level.
