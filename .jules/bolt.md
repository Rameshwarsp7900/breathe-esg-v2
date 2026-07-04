## 2026-07-04 - Dashboard Query Consolidation & N+1 Fix
**Learning:** Multiple independent aggregations on the same queryset and redundant lookups on related tables (like PlantCode) significantly bloat database query counts in the dashboard view.
**Action:** Use `qs.aggregate()` with conditional filters to fetch all metrics in one trip. Always fetch related static data (like plant lists) once and process in Python rather than calling `.distinct().values_list()` multiple times.
