## 2026-06-13 - [Dashboard Query Consolidation]
**Learning:** Consolidating multiple `qs.aggregate()` calls with conditional filters (Q objects) and reusing in-memory lists for metadata lookups (like `PlantCode`) can significantly reduce database round-trips in complex reporting views.
**Action:** When building dashboard views, look for opportunities to combine status counts, totals, and available filter options into fewer database calls.
