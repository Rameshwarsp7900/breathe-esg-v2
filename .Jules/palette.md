## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-05-16 - [Keyboard Accessible StatCards]
**Learning:** Interactive dashboard components (like StatCards) should use semantic 'button' elements instead of 'div's to ensure keyboard and screen reader accessibility. When switching to buttons, explicit CSS resets (background, border, font, text-alignment) are necessary to maintain design consistency across browsers.
**Action:** Always prefer semantic elements for interactive components and use a dedicated interactive class (e.g., .card-interactive) to manage hover and focus-visible states centrally.
