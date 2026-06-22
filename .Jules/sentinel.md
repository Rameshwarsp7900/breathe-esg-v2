## 2025-05-15 - Information Leakage & Brute Force Prevention
**Vulnerability:** Information leakage through unhandled exceptions and lack of rate limiting on the login endpoint.
**Learning:** Default Django/DRF error handlers can expose internal stack traces or exception messages that reveal system internals. Additionally, without explicit rate limiting, the login endpoint is vulnerable to credential stuffing and brute-force attacks.
**Prevention:** Always mask 500 errors with generic messages in production and apply throttling decorators to sensitive authentication endpoints.
