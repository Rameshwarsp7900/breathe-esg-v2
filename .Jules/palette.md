## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-05-16 - [Standardizing Interactive Cards and Focus States]
**Learning:** Clickable dashboard cards were non-semantic `div` elements, making them inaccessible to keyboard and screen reader users. Global focus states were also missing, creating a "dead" experience for keyboard navigation.
**Action:** Use the `.card-interactive` utility class for any clickable card component and ensure it renders as a semantic `<button>` when an `onClick` prop is present. Combined with global `:focus-visible` styles, this provides a consistent, high-contrast, and tactile experience across the app.
