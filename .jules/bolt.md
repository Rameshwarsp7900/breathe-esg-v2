## 2025-05-14 - N+1 Query in IngestionBatchSerializer
**Learning:** The `IngestionBatchSerializer` uses a `SerializerMethodField` to fetch the uploader's name. When serializing a list of batches, this triggers a separate database query for every batch to fetch the `User` object, leading to an N+1 performance bottleneck.
**Action:** Always use `.select_related('uploaded_by')` when querying `IngestionBatch` models that will be serialized using `IngestionBatchSerializer`.
