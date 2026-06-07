## 2026-06-07 - Fix Authorization Bypass for 'viewer' role
**Vulnerability:** Missing Authorization Check (Bypass)
**Learning:** The application checked for tenant membership but failed to enforce role-specific permissions for sensitive actions like approving/editing records and managing plant codes.
**Prevention:** Always use a centralized helper that enforces both tenant membership and role requirements (RBAC) for any non-read-only action.
