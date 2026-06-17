# Bolt's Journal - Critical Learnings Only

## 2025-05-14 - Initializing Bolt's Journal
**Learning:** Starting the performance-focused journal to track critical performance learnings.
**Action:** Will update this journal with significant performance insights discovered during the mission.

## 2025-05-14 - Consolidating Dashboard Aggregations
**Learning:** Consolidating multiple `Count` and `Sum` operations into a single `.aggregate()` call with conditional filters (`filter=Q(...)`) significantly reduces database round-trips for complex dashboards. Additionally, using `select_related` on serialization targets prevents N+1 query patterns.
**Action:** Always look for opportunities to batch related aggregations and pre-fetch data for serializers in read-heavy views.
