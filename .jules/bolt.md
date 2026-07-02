## 2025-05-14 - Dashboard Query Consolidation

**Learning:** The dashboard view was executing 14 separate database queries to build the summary statistics and filter options. By using Django's `aggregate()` with conditional filters (Q objects) and consolidating redundant lookups on related models like `PlantCode`, the query count was reduced significantly without losing functionality.

**Action:** Always look for opportunities to use conditional aggregation in Django to fetch multiple metrics in a single database round-trip. For filter options that merge data from multiple sources (e.g., PlantCodes and Record countries), fetch the base objects once and derive the unique sets in Python.
