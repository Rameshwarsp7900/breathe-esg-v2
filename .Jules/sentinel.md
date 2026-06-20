# Sentinel Journal 🛡️

## 2025-05-14 - [Initial Scan]
**Vulnerability:** Broken Access Control in `EmissionRecordViewSet` and `PlantCodeViewSet`.
**Learning:** The application uses a custom role-based access control (RBAC) system with 'admin', 'analyst', and 'viewer' roles, but many mutation endpoints in `EmissionRecordViewSet` and `PlantCodeViewSet` do not check the user's role, allowing 'viewer' users to perform actions like approving records or modifying plant codes.
**Prevention:** Always enforce role checks in ViewSet actions that perform write operations. Use a centralized helper like `_get_tenant_membership` with `require_role` parameter.
