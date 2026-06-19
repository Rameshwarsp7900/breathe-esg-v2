## 2025-05-15 - Broken Access Control in Record Management

**Vulnerability:** Mutation actions (approve, flag, reject, lock, edit) in `EmissionRecordViewSet` and CRUD operations in `PlantCodeViewSet` lacked explicit role verification.

**Learning:** Although the system used row-level multi-tenancy, it failed to differentiate between 'viewer' and 'analyst'/'admin' roles for sensitive write operations. This allowed users with read-only access to modify or approve carbon emission data, compromising audit integrity.

**Prevention:** Always use a centralized authorization helper (e.g., `_get_tenant_membership`) with explicit role requirements for every mutating action in a `ViewSet`. For `ModelViewSet`, override `perform_create`, `perform_update`, and `perform_destroy` to enforce role-based write restrictions.
