# Bolt's Performance Journal - Critical Learnings

## 2025-05-14 - Initial Setup
**Learning:** Started the journal to track critical performance learnings for the Breathe ESG application.
**Action:** Will document surprising bottlenecks or rejected optimizations here.

## 2025-05-14 - Dashboard and Batch Listing Optimization
**Learning:** Consolidating multiple `Count` and `Sum` aggregations into a single `qs.aggregate()` call significantly reduces database round-trips. Also, N+1 query overhead in DRF serializers can be easily mitigated using `.select_related()`.
**Action:** Always look for opportunities to use conditional aggregation for dashboard metrics and ensure `select_related` or `prefetch_related` is used for all foreign keys accessed in serializers.
