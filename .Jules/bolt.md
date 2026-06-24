# Bolt's Performance Journal

## 2025-05-15 - [Dashboard Stats Query Consolidation]
**Learning:** Combining multiple aggregation queries into a single `qs.aggregate()` call significantly reduces database round-trips (from 15 to 9 in this case). While total execution time might be dominated by Python-level processing (like iterating over large JSONFields), reducing RTT improves overall system throughput and reduces DB load.
**Action:** Always look for opportunities to use conditional aggregation (`Count(..., filter=Q(...))`) to fetch multiple statistics in a single query.

## 2025-05-15 - [N+1 Query in Batch Serialization]
**Learning:** Even if a queryset is filtered, serializing it with a nested related field (like `uploaded_by` for an `IngestionBatch`) will trigger N+1 queries if `select_related` is not used.
**Action:** Proactively add `select_related` or `prefetch_related` to all queries whose results are passed to a serializer.
