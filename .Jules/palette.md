## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2026-06-14 - [Semantic Accessibility in Dashboards]
**Learning:** Dashboard components using `div` with `onClick` are inaccessible to keyboard users and screen readers. Refactoring these to semantic `button` elements provides native tab-stop and keyboard interaction support.
**Action:** When refactoring to `button`, ensure default browser styles (like `textAlign` and `fontFamily`) are normalized and that visual feedback (hover/elevation) is also implemented for the focus state.
