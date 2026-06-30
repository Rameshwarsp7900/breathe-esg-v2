## 2025-05-15 - Consolidating Aggregations in Dashboard Views
**Learning:** Multiple separate database calls for counts and sums in a dashboard view (e.g., `qs.count()`, `qs.filter().aggregate()`) can be consolidated into a single `qs.aggregate()` call using conditional filters (`filter=Q(...)`). This significantly reduces database round-trips.
**Action:** Always look for opportunities to combine multiple metrics into a single aggregation in summary views.

## 2025-05-15 - Optimizing Master Data Lookups
**Learning:** Fetching small master data tables (like `PlantCode`) once into memory as a list or set is often faster than performing multiple `.values_list().distinct()` or filtered queries on the same table within a single request.
**Action:** For tables with limited rows (hundreds), prefer a single fetch and Python-side processing for derived fields like unique country/region lists.
