# Bolt's Performance Journal ⚡

This journal tracks critical performance learnings, anti-patterns, and baseline metrics for the Breathe ESG application.

## 2026-06-21 - [Optimized Dashboard Aggregations]
**Learning:** Consolidating multiple `Count`, `Sum`, and model-level filtering queries into a single `qs.aggregate(filter=Q(...))` call significantly reduces database round-trips. In this case, it reduced query count for the dashboard from 13 to 9.
**Action:** Always look for opportunities to use conditional aggregation when multiple metrics from the same base queryset are needed.

## 2026-06-21 - [PlantCode Lookup Consolidation]
**Learning:** Fetching raw values using `.values()` and processing unique lists in memory is faster than multiple separate `.distinct().values_list()` calls to the database, especially for lookup tables like `PlantCode`.
**Action:** Batch lookups for metadata/filter data into a single query and process unique/sorted lists in Python.
