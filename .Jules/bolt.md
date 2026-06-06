## 2025-05-15 - [Optimization] IngestionBatch N+1 Queries
**Learning:** The `IngestionBatchSerializer` patterns (and potentially others) that access related user data (like `uploaded_by`) trigger N+1 queries if the queryset in the view does not use `select_related`. In `dashboard_stats` and `IngestionBatchViewSet`, this was causing a query for every batch to fetch the user's name.
**Action:** Always use `.select_related('uploaded_by')` when querying `IngestionBatch` objects that will be serialized, especially in list views or dashboards.
