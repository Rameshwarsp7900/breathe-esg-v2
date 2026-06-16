## 2025-05-15 - [CRITICAL] Broken Access Control on Sensitive Actions
**Vulnerability:** 'Viewer' users were able to perform administrative actions (approve, reject, edit, lock) on emission records and manage plant codes because authorization was only checking for tenant membership, not specific roles.
**Learning:** Generic tenant-level authorization helpers often overlook granular role requirements unless explicitly designed to handle multiple roles and enforced at the view level.
**Prevention:** Always use an authorization helper that supports role-based checks and enforce these checks on all state-changing operations (POST/PATCH/DELETE) in API ViewSets. Use a custom exception handler to map `PermissionError` to a 403 Forbidden status for consistent error reporting.
