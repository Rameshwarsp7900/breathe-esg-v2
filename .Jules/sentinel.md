# 🛡️ Sentinel's Security Journal

## 2025-06-23 - [Broken Access Control]
**Vulnerability:** RBAC was not enforced on write operations (approve, flag, reject, edit, bulk actions) in `EmissionRecordViewSet` and `PlantCodeViewSet`. Any authenticated user with a tenant membership, even with the 'viewer' role, could modify data.

**Learning:** Relying on `IsAuthenticated` at the ViewSet level is insufficient when the application logic requires role-based permissions. The `_get_tenant_membership` helper was available but not consistently used to enforce roles on sensitive actions. Additionally, the global exception handler was leaking exception details when `DEBUG=False`.

**Prevention:**
1. Always use `_get_tenant_membership(..., require_role=['admin', 'analyst'])` (or similar) in any view action that modifies state.
2. Ensure reproduction tests are added for RBAC to prevent regressions.
3. Keep the global exception handler strict about masking details in production.
