# Bolt's Performance Journal

## 2025-05-15 - Dashboard N+1 and Aggregation Consolidation
**Learning:** The dashboard was performing separate queries for different aggregations on the same table and suffered from an N+1 problem when serializing recent ingestion batches because of a missing `select_related('uploaded_by')`.
**Action:** Consolidate multiple `EmissionRecord` aggregations into a single query using `annotate` and `aggregate`. Always use `select_related` for foreign keys that will be accessed during serialization in a list view.
