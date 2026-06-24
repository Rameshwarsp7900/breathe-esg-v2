# Sentinel Journal - Breathe ESG

## 2025-05-15 - RBAC Enforcement in EmissionRecordViewSet
**Vulnerability:** Broken Access Control (BAC). Users with 'viewer' role can perform write actions (approve, flag, reject, edit) on emission records.
**Learning:** ViewSet actions were relying on `get_object()` which only checked for tenant membership, not specific roles. Model methods also lacked role verification.
**Prevention:** Always enforce role checks at the ViewSet action level or within model methods when dealing with multi-role multi-tenant applications.
