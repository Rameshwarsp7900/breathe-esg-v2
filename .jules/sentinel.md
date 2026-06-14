## 2025-05-14 - Missing RBAC on Sensitive Actions
**Vulnerability:** Broken Access Control. Users with the 'viewer' role were able to perform write operations (approve, flag, reject, edit) on emission records and manage plant codes because roles were not explicitly checked in those actions.
**Learning:** The application used `_get_tenant_membership` for tenant isolation but didn't consistently use the `require_role` parameter for RBAC across all viewset actions.
**Prevention:** Always verify roles using `require_role` in `_get_tenant_membership` for any action that modifies data. Use DRF hooks like `perform_create`, `perform_update`, and `perform_destroy` to centralize these checks for standard viewset actions.
