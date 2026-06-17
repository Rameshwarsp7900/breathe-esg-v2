# Sentinel Security Journal 🛡️

## 2025-05-22 - Broken Access Control in Emission Records and Plant Codes
**Vulnerability:** Authorization Bypass (Broken Access Control) on sensitive data modification endpoints.
**Learning:** The application lacked explicit role-based access control (RBAC) on several POST/PATCH/DELETE endpoints, allowing users with the 'viewer' role to perform administrative actions such as approving emission records or creating plant codes. While `_get_tenant_membership` checked for tenant access, it didn't consistently enforce role requirements unless explicitly requested, which was missing in many actions.
**Prevention:** Always use a centralized authorization helper that supports role validation and ensure every state-changing endpoint explicitly specifies the required roles.
