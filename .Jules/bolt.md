## 2025-05-15 - Dashboard Query Consolidation
**Learning:** Consolidating multiple `Count` and `Sum` aggregations into a single `qs.aggregate()` call with conditional filters (`filter=Q(...)`) effectively reduces database round-trips. Similarly, fetching multiple fields from a related model using `.values()` and processing them in Python is more efficient than multiple `distinct()` or `values_list()` queries.
**Action:** Always check for repeated queries on the same queryset in dashboard views and use conditional aggregation to batch them.
