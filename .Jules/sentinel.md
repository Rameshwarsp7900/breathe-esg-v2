## 2026-06-13 - [Broken Function Level Authorization]
**Vulnerability:** Users with the 'viewer' role could bypass authorization to perform state-changing actions (approve, edit, delete) on emission records and plant codes.
**Learning:** While tenant-level isolation was enforced, action-level Role-Based Access Control (RBAC) was missing in several ViewSet methods. The system relied on a helper that didn't defaults to a restrictive role, and the global exception handler didn't map Python's built-in `PermissionError` to a 403 response, leading to inconsistent error reporting.
**Prevention:** Use a centralized `_check_role` helper in all ViewSets for any non-read action. Ensure the global exception handler explicitly maps authorization-related exceptions to 403 Forbidden to fail securely.
