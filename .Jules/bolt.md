# Bolt's Performance Journal - Breathe ESG

This journal tracks critical performance learnings, anti-patterns, and baseline metrics for the Breathe ESG application.

## 2025-01-24 - Journal Created
**Learning:** Initializing Bolt's journal to track performance optimizations.
**Action:** Always document significant findings and measurable impacts here.

## 2025-01-24 - [Optimized dashboard_stats and IngestionBatch list]
**Learning:** Consolidating multiple `Count` and `Sum` aggregations into a single `qs.aggregate()` call with conditional filters (`Q` objects) significantly reduces database round-trips. Similarly, merging multiple small metadata queries (like `PlantCode` filters) into one `.values()` call and processing in Python improves efficiency.
**Action:** Always look for opportunities to batch aggregations and metadata lookups in high-traffic dashboard endpoints.
