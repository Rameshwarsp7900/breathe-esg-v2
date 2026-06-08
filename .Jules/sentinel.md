## 2026-06-08 - [Broken Access Control] Enforced RBAC across views
**Vulnerability:** Broken Access Control (Missing Authorization) allowed 'viewer' roles to perform sensitive actions like approving records, editing data, and managing plant codes.
**Learning:** A centralized membership helper existed but was underutilized for role enforcement. View actions trusted that authenticated members had sufficient permissions without explicit role verification.
**Prevention:** Always use a standardized authorization helper (like the improved `_get_tenant_membership`) to verify both tenancy AND role requirements in every sensitive endpoint. Automated security tests should specifically target role boundaries.
