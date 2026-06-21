# Sentinel Security Journal

## 2026-06-21 - Broken Access Control on Data Modification Endpoints
**Vulnerability:** 'Viewer' users were able to perform administrative and analytical actions such as approving/rejecting emission records and creating/modifying plant codes.
**Learning:** The application implemented multi-tenancy and authentication but lacked consistent authorization (RBAC) checks on data-modifying view actions. Relying solely on `IsAuthenticated` is insufficient when different roles exist within a tenant.
**Prevention:** Always use a helper or decorator to verify both tenant membership AND role requirements for every non-safe (POST, PUT, PATCH, DELETE) operation. Ensure `PermissionError` from these checks is caught by a global handler to return 403 Forbidden.
