## 2025-05-14 - Consolidated Dashboard Aggregation
**Learning:** Consolidating multiple `Count` and `Sum` aggregations into a single `qs.aggregate()` call with conditional filters significantly reduces database round-trips (from 11 to 8 in this app). Combining related metadata lookups (like `PlantCode` details) into a single `.values()` query further improves efficiency.
**Action:** Always look for opportunities to group independent aggregations on the same queryset into a single database hit using conditional `Q` objects.
