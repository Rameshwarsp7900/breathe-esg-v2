## 2025-05-14 - Broken Access Control in ViewSet Actions
**Vulnerability:** RBAC check missing in custom `@action` methods and ModelViewSet lifecycle hooks.
**Learning:** Even if a ViewSet is `ReadOnlyModelViewSet`, custom `@action(methods=['post'])` methods bypass the read-only restriction and require explicit authorization checks. Standard `ModelViewSet` methods also need explicit role enforcement if the global permission is only `IsAuthenticated`.
**Prevention:** Always verify user roles within sensitive actions or use custom Permission classes that check tenant-specific roles.
