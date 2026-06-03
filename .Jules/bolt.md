## 2025-05-15 - N+1 query pattern in Serializers
**Learning:** The `IngestionBatchSerializer` uses a `SerializerMethodField` and accesses `uploaded_by` properties, which triggers an N+1 query bottleneck if the queryset is not pre-fetched using `select_related('uploaded_by')`. This is particularly impactful in the Dashboard view where multiple batches are listed.
**Action:** Always use `.select_related('uploaded_by')` when querying `IngestionBatch` records that will be passed to `IngestionBatchSerializer`.
