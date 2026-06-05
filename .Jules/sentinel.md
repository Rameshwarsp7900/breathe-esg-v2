## 2026-06-05 - Masking Exception Details in Production
**Vulnerability:** Information Disclosure via raw exception strings in API responses.
**Learning:** Default DRF behavior or custom catch-all handlers often return `str(exc)` which can leak database schema, internal paths, or integration secrets when `DEBUG=False` is not properly checked in the handler.
**Prevention:** Always wrap unhandled exception responses in a check for `settings.DEBUG` and return a generic message in production. Ensure global exception handlers (`EXCEPTION_HANDLER` in DRF) and local `try/except` blocks in views are consistent.
