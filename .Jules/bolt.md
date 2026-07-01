# Bolt's Performance Journal

## 2025-05-15 - Consolidating Dashboard Queries
**Learning:** The dashboard view was executing 14-18 queries due to separate count/sum operations and an N+1 issue in `recent_batches`. Consolidated aggregation using `Q` filters and `select_related` for batches. Also found that fetching `PlantCode` metadata once as a list is more efficient than multiple `.values_list().distinct()` calls for this small-scale metadata.
**Action:** Always look for opportunities to use `qs.aggregate()` with conditional filters to merge multiple metrics into one database round-trip. Ensure `select_related` is used for any foreign keys accessed during list serialization.
