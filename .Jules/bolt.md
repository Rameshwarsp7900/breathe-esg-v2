## 2026-06-25 - [Dashboard Query Consolidation]
**Learning:** Multiple separate queries for counts, sums, and filter options in the main dashboard view created significant overhead (~13 queries). Consolidating these into single grouped annotations and processing lists in memory reduced the query count by ~30% and improved latency.
**Action:** Always check for opportunities to use a single .values().annotate() call to gather multiple stats at once instead of separate .count() or .aggregate() calls.
