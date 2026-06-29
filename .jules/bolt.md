## 2026-06-29 - Consolidated Aggregation in Dashboard

**Learning:** Using Django's `.aggregate()` with conditional filters (e.g., `Count('id', filter=Q(status='pending_review'))`) is significantly more efficient than multiple separate queries for each status count. It reduced the database round-trips for dashboard KPIs from 7 queries down to 1. Additionally, fetching a related model list once (`PlantCode`) and processing unique values (countries, regions) in Python is faster than issuing multiple `distinct()` queries to the database.

**Action:** Always look for opportunities to use conditional aggregation when fetching multiple metrics from the same queryset. For filter options derived from related models, prefer a single fetch of the objects over multiple distinct value lookups.
