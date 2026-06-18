## 2025-05-20 - [Fixing Broken Access Control and Information Disclosure]
**Vulnerability:** Users with 'viewer' roles were able to perform sensitive data mutations (approvals, deletions) due to missing role checks in DRF ViewSets. Additionally, 500 errors leaked internal exception details when `DEBUG=False`.
**Learning:** Even with tenant-scoping, explicit role verification is required for all state-changing actions. Standardizing this in a helper like `_get_tenant_membership` and a global exception handler ensures defense-in-depth.
**Prevention:** Always verify roles against an allowed list for any non-GET request. Use a custom DRF exception handler to mask system details in production.
