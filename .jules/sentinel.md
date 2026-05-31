# Sentinel's Journal - Critical Security Learnings

## 2025-05-15 - Information Disclosure in Global and Local Error Handlers
**Vulnerability:** Raw exception details (including stack traces or internal messages) were being returned to the client in API responses from both the global `custom_exception_handler` and the `chatbot_view`.
**Learning:** Using `str(exc)` or `str(e)` directly in response bodies without checking `DEBUG` status exposes internal system details to potential attackers, which can be used to map the application's architecture or exploit specific library vulnerabilities.
**Prevention:** Always mask raw exception details in production (`DEBUG=False`). Return a generic error message to the client while logging the full exception details on the server for debugging purposes.
