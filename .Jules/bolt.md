## 2025-05-15 - Dashboard Query Consolidation & N+1 Fix
**Learning:** Consolidating multiple `Count` and `Sum` operations into a single Django `aggregate()` call with `filter=Q(...)` reduced dashboard database round-trips by 50% (from 18 to 9 queries).
**Action:** Use conditional aggregation in Django views to fetch summary statistics in one query instead of multiple `count()` or `sum()` calls.

## 2025-05-15 - Frontend Hook Placement
**Learning:** Wrapping data transformations in `useMemo` is effective but must be placed before any conditional early returns (like `if (loading) return ...`) to avoid breaking the Rules of Hooks.
**Action:** Always declare all hooks at the very top of the functional component, using optional chaining (`stats?.data`) if the data might be null initially.
