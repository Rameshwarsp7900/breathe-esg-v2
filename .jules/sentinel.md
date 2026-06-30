## 2026-06-30 - Incomplete RBAC Enforcement for 'Viewer' Role
**Vulnerability:** Users with the 'viewer' role were able to perform administrative actions such as approving, flagging, rejecting, and editing emission records, as well as managing plant codes and using the AI chatbot.
**Learning:** The application used a simple role check in some places but lacked a centralized, enforced mechanism across all sensitive ViewSet actions and standalone views.
**Prevention:** Use a centralized RBAC helper that supports role lists and ensure every state-changing action or sensitive feature access explicitly calls this helper.
