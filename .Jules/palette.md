## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-05-16 - [Dashboard StatCard Accessibility]
**Learning:** Dashboard summary cards were implemented as clickable `div` elements, which are not accessible to keyboard users. Refactoring them to semantic `button` elements (when clickable) provides native Enter/Space support and screen reader recognition.
**Action:** Use semantic HTML elements (like `button` for actions) instead of `div` with `onClick`. When using React state for focus/hover feedback, track them separately to ensure visual persistence when the mouse leaves a focused element.
