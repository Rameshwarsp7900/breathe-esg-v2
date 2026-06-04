## 2026-06-04 - Information Disclosure through Unmasked Exceptions
**Vulnerability:** Raw exception messages were being returned to the client in the `detail` field of 500 error responses, potentially leaking sensitive system internals.
**Learning:** Default Django REST Framework exception handlers and manual `try/except` blocks often use `str(e)` for error details. While useful for debugging, this leaks internal state when `DEBUG=False`.
**Prevention:** Mask raw exception details in production by checking `settings.DEBUG` in global exception handlers and manual error responses.
