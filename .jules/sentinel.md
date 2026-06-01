## 2025-05-15 - Authorization Bypass in EmissionRecord and PlantCode
**Vulnerability:** Authorization bypass allowing 'viewer' role to perform sensitive actions like approving/rejecting records or creating/modifying plant codes.
**Learning:** The application used a custom `_get_tenant_membership` helper but didn't consistently use its `require_role` parameter in all ViewSet actions. `ReadOnlyModelViewSet` actions and `ModelViewSet` overrides lacked explicit RBAC checks.
**Prevention:** Always enforce role checks at the ViewSet or action level. Use a decorator or common utility that explicitly validates the user's role against a set of allowed roles for any mutating operation.
