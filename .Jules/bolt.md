# Bolt Performance Journal

## 2026-06-27 - Optimized Dashboard Queries

**Learning:** The dashboard view was executing 16 queries to aggregate simple metrics and list recent batches. By using Django's `aggregate()` with conditional `Count` (using `Q` filters) and consolidating multiple redundant lookups on `PlantCode` into a single `.values()` query, the query count was reduced to 9. Additionally, `select_related('uploaded_by')` was essential for both the dashboard's "recent batches" list and the main "batch history" view to avoid N+1 queries during serialization.

**Action:** Always prefer conditional aggregation in a single query over multiple `count()` or `sum()` calls. When serializing lists of models with foreign keys, proactively check for N+1 query patterns and use `select_related` or `prefetch_related`.
