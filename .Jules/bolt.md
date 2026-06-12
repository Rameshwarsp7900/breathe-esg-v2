# Bolt's Performance Journal

## 2025-05-15 - Dashboard Query Consolidation
**Learning:** Consolidating multiple `Count` and `Sum` aggregations into a single `.aggregate()` call significantly reduces database round-trips. In this case, it reduced query count from 14 to 9. Also, fetching `PlantCode` metadata in a single query instead of multiple `distinct()` calls further optimized the dashboard.
**Action:** Always look for opportunities to combine multiple small queries on the same queryset into a single aggregation.
