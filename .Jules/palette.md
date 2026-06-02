## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2026-06-02 - [Robust Accessible Focus Styles]
**Learning:** When implementing focus indicators to match hover styles, avoid direct DOM manipulation (e.g., `e.currentTarget.style`). This is fragile in React as re-renders can overwrite manual style changes.
**Action:** Use React state (e.g., `isInteracting`) or conditional CSS classes to apply focus and hover styles consistently. This ensures accessibility states are persistent and reactive to component lifecycle.
