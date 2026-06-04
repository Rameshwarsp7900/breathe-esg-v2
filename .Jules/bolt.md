# Bolt Performance Journal

## 2025-05-15 - Resolve N+1 query bottleneck in IngestionBatch serialization
**Learning:** The `IngestionBatchSerializer` includes a `SerializerMethodField` that accesses the `uploaded_by` User relationship. Without `select_related('uploaded_by')`, each batch in a list triggers an additional SQL query to fetch the user details, leading to an N+1 performance bottleneck.
**Action:** Always use `.select_related('uploaded_by')` when querying `IngestionBatch` records that will be serialized using `IngestionBatchSerializer`.
