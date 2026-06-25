## 2026-06-25 - Fix Broken Access Control and Information Leakage
**Vulnerability:** Missing RBAC on critical emission record actions (approve, reject, edit) and detailed error leakage in 500 responses.
**Learning:** Centralizing authorization checks in a helper and utilizing a global exception handler ensures consistent security enforcement and prevents leaking sensitive internal details.
**Prevention:** Always use centralized authorization helpers for RBAC and ensure the exception handler masks internal errors when `DEBUG=False`.
