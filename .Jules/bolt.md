## 2026-06-07 - Consolidated Dashboard Aggregations
**Learning:** The dashboard view was previously triggering separate database round-trips for the total record count, global CO2e sum, and status-based counts. By using conditional aggregation (`Count('id', filter=Q(status='...'))`), these can all be collapsed into a single SQL statement.
**Action:** When implementing summary or dashboard views, prioritize `QuerySet.aggregate()` with conditional filters over multiple filtered `count()` or `Sum()` calls to minimize database latency.

## 2026-06-07 - Fixing N+1 in Serialized List Views
**Learning:** List views that serialize related objects (e.g., `recent_batches` showing `uploaded_by` names) are prone to N+1 queries. Benchmarking confirmed that for 10 batches, 10 additional queries were being made to fetch user details.
**Action:** Always inspect serializers for `SerializerMethodField` or related object access and apply `.select_related()` or `.prefetch_related()` to the source QuerySet.
