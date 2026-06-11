# Bolt's Journal - Performance Optimizations

This journal documents critical performance-related learnings in the Breathe ESG codebase.

## 2025-05-15 - Dashboard Query Consolidation
**Learning:** The `dashboard_stats` view was making 13-14 separate queries for various counts, sums, and filter options. Consolidating these into a single `qs.aggregate()` with conditional filters and a single `PlantCode.objects.values()` call reduced the query count to 9. Also discovered an N+1 query in `IngestionBatchSerializer` when listing recent batches due to the `uploaded_by` relation.
**Action:** Always check for N+1 when using `IngestionBatchSerializer` in list views and prefer consolidated `aggregate()` calls over multiple `count()`/`sum()` calls on the same queryset.
