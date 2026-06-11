## 2026-06-11 - Broken Access Control in Record and Plant Management
**Vulnerability:** Authorization bypass allowing 'viewer' users to perform write operations (approve, edit, delete).
**Learning:** The application defined roles but did not consistently enforce them in all ViewSet actions. Using `_get_tenant_membership` without `require_role` only checked for membership, not role permissions.
**Prevention:** Always use explicit role checks for sensitive operations. Standardize role verification in a helper or decorator.
