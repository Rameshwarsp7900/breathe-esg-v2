## 2026-07-01 - Role-Based Access Control (RBAC) Enforcement
**Vulnerability:** The 'viewer' role was able to perform write operations (approve, edit, create plant codes, use chatbot) because RBAC checks were missing or inconsistently applied in the views.
**Learning:** Using a central helper like `_get_tenant_membership` is effective, but it must be enhanced to support multiple roles and consistently used across all mutation endpoints. Standardizing the exception handling for `PermissionError` ensures a clean 403 response without leaking details.
**Prevention:** Always verify role requirements for any endpoint that modifies state or accesses sensitive analytical features. Use automated tests to verify restrictions for all defined roles.
