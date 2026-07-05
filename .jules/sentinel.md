## 2026-07-05 - Information Leakage in 500 Responses
**Vulnerability:** Internal exception messages (including potentially sensitive details like file paths or database errors) were exposed to the client in the `detail` field of 500 Internal Server Error responses.
**Learning:** Default exception handling or generic `try-except` blocks often include the exception string in the response for debugging, which is unsafe in production.
**Prevention:** Always mask unhandled or generic exceptions in the API layer, ensuring only generic error messages are returned to the client while logging full details server-side.
