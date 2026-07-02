## 2026-07-02 - Role-Based Access Control (RBAC) Enforcement
**Vulnerability:** Authorization bypass where 'viewer' users could perform write operations (approve, edit, delete) on emission records and plant codes, and access the AI chatbot.
**Learning:** Inconsistent RBAC implementation across ViewSets and function-based views led to security gaps. While multi-tenancy was enforced (slug-based lookup), role-based permissions were often omitted or manually checked in a non-standardized way.
**Prevention:** Standardized the `_get_tenant_membership` helper to support mandatory role verification against a list of allowed roles. Integrated this with a global `custom_exception_handler` that masks `PermissionError` as a 403 Forbidden response, ensuring a unified security posture across the API.
