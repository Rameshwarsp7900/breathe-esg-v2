# Bolt's Performance Journal

## 2025-05-14 - Initializing Bolt's Journal
**Learning:** Starting the mission to keep the Breathe ESG application lightning fast.
**Action:** Always measure before and after optimizations.

## 2025-05-14 - Consolidated Dashboard Aggregations
**Learning:** The dashboard view was making 14 separate database queries. By using conditional aggregation in Django (Count with filter=Q) and consolidating metadata lookups into a single query processed in-memory, I reduced the round-trips to 9.
**Action:** Always check if multiple .count() or .aggregate() calls on the same queryset can be combined into one. Use select_related to avoid N+1 queries during serialization.
