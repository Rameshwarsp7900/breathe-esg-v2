## 2026-06-26 - Missing Rate Limiting on Authentication Endpoints
**Vulnerability:** The `login_view` lacked any form of rate limiting, making it susceptible to brute-force and credential-stuffing attacks.
**Learning:** Default Django/DRF configurations do not always enforce rate limits on custom auth views. Explicitly applying `throttle_classes` is necessary for sensitive endpoints.
**Prevention:** Always implement `AnonRateThrottle` or `UserRateThrottle` on authentication and other sensitive endpoints (e.g., password reset, file ingestion). Use named URL patterns to ensure security tests can reliably target these endpoints.
