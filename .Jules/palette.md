## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-05-16 - [Semantic Buttons for Interactive Cards]
**Learning:** Refactoring clickable `div` cards to semantic `button` elements is critical for keyboard accessibility and screen readers, but requires explicit CSS normalization (e.g., `textAlign: 'left'`, `fontFamily: 'inherit'`) to override default browser button styles.
**Action:** Always use semantic `button` elements for clickable dashboard items and centralize interaction styles in CSS (e.g., `.card-interactive`) to ensure `:focus-visible` states are consistently applied.
