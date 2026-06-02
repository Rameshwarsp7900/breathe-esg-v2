## 2025-06-02 - N+1 Queries in IngestionBatch Serialization
**Learning:** The `IngestionBatchSerializer` includes a `SerializerMethodField` that accesses the `uploaded_by` User model to retrieve the full name. This triggers an N+1 query problem when listing batches or showing recent batches on the dashboard, as Django's default behavior is to fetch the User object only when accessed.
**Action:** Always use `.select_related('uploaded_by')` when querying `IngestionBatch` objects that will be serialized by `IngestionBatchSerializer`.
