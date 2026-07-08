# Bolt's Performance Journal

## 2025-05-15 - Initial Performance Audit
**Learning:** Identified N+1 query patterns in `IngestionBatchViewSet` (fetching `uploaded_by` for every batch) and redundant database round-trips in `dashboard_stats` (separate queries for counts, sums, and filter options).

**Baseline Metrics:**
- `IngestionBatchViewSet.list`: 13 queries (for 10 batches + auth/tenant overhead)
- `dashboard_stats`: 18 queries (for various aggregations and distinct filter values)

**Action:**
- Use `.select_related('uploaded_by')` to eliminate N+1 queries.
- Consolidate aggregations into a single query using `django.db.models.aggregate`.
- Fetch `PlantCode` records once and derive filter options in Python to reduce redundant `.values_list().distinct()` calls.
