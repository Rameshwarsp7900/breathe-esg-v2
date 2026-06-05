# Bolt's Performance Journal

## 2025-06-05 - IngestionBatch N+1 Query Anti-pattern
**Learning:** The `IngestionBatchSerializer` includes a `SerializerMethodField` that accesses the `uploaded_by` user's full name or username. This causes an N+1 query problem when serializing a list of batches if the queryset doesn't use `.select_related('uploaded_by')`.
**Action:** Always include `.select_related('uploaded_by')` when querying `IngestionBatch` objects that will be serialized, especially in list views or dashboard components.
