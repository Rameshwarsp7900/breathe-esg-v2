## 2025-05-15 - Role-Based Access Control and Information Disclosure

**Vulnerability:** Insufficient RBAC enforcement for 'viewer' role on sensitive endpoints (approve, edit, ingest) and potential information disclosure via unhandled 500 errors or explicit `str(e)` in error responses.

**Learning:** The application relied on manual role checks in some views but missed them in others (like `EmissionRecordViewSet` actions or `PlantCodeViewSet` write operations). Furthermore, local `try...except` blocks often leaked internal exception details in 400/500 responses, which could reveal database structure or internal logic.

**Prevention:**
1. Use a centralized RBAC helper like `_get_tenant_membership` that supports role lists and consistently apply it across all write-capable views.
2. Implement a global exception handler that catches expected business logic errors (like `PermissionError`) and masks all other unhandled exceptions when `DEBUG=False`.
3. Avoid using `str(e)` in API responses unless it's guaranteed to be a user-friendly message. Reference a safe message or use the global handler.
