## 2026-07-07 - Generic Error Responses
**Vulnerability:** Information leakage through verbose 500 Internal Server Error responses.
**Learning:** Returning `str(exc)` in the `detail` field of error responses can expose sensitive internal details like database schema, file paths, or third-party API keys.
**Prevention:** Always use generic error messages for 500 errors. Log the actual exception internally for debugging but never expose it to the client.

## 2026-07-07 - Missing Rate Limiting
**Vulnerability:** Brute-force and resource exhaustion risks on sensitive endpoints (`login_view`, `chatbot_view`).
**Learning:** Endpoints that perform expensive operations (like AI requests) or sensitive actions (like authentication) must be protected with rate limiting to prevent abuse.
**Prevention:** Use Django REST Framework's throttling classes to enforce rate limits on sensitive views. Prefer `ScopedRateThrottle` for specific view-level control.
