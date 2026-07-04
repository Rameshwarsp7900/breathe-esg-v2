# Sentinel's Security Journal

## 2026-07-04 - [RBAC Enforcement & Error Masking]
**Vulnerability:** Insufficient RBAC on sensitive write operations (approve, edit, ingest, chatbot) and information leakage in 500 error responses.
**Learning:** The application relied on granular role checks within some views but lacked a standardized, centralized enforcement mechanism across all sensitive endpoints, allowing 'viewer' users to perform administrative actions. Additionally, the default exception handler leaked internal details.
**Prevention:** 1) Use the enhanced `_get_tenant_membership` helper to enforce role requirements at the start of every sensitive view/action. 2) Catch `PermissionError` globally in `custom_exception_handler` to return 403 Forbidden. 3) Mask the `detail` field in 500 error responses to prevent information leakage.
