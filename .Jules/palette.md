## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2026-06-11 - [Standardizing Interactive Card Components]
**Learning:** Refactored JS-based hover logic (onMouseEnter/Leave) to CSS-based `:hover` and `:focus-visible` states. This reduces re-renders and ensures that keyboard users receive the same visual feedback (elevation and shadow) as mouse users.
**Action:** Use the `.card-interactive` class and semantic `<button>` elements for all clickable card-like surfaces to maintain a consistent focus-ring experience and keyboard accessibility.
