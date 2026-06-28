## 2025-05-22 - [Broken Access Control in ViewSets]
**Vulnerability:** Authenticated users with 'viewer' roles could perform write operations (approve, reject, edit, lock) on emission records and manage plant codes.
**Learning:** Tenant-level isolation was enforced via `_get_tenant_membership`, but it didn't verify specific roles (admin/analyst) for mutation actions. Many DRF viewsets and custom actions lacked explicit role-based checks.
**Prevention:** Always use `require_role` when calling `_get_tenant_membership` for any action that modifies state. Centralize authorization logic and verify it with automated RBAC tests that cover all user roles.
