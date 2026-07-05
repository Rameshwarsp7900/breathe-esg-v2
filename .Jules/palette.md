## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-05-20 - [Semantic Accessibility and CSS-based Interactivity]
**Learning:** Clickable dashboard cards were implemented as `div` elements with manual JavaScript-based hover logic, which breaks keyboard navigation and screen reader support.
**Action:** Use semantic elements (e.g., `<button>` for actions) and the `.card-interactive` CSS class for consistent, accessible hover and focus indicators without JavaScript overhead.
