## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-06-05 - [Consistent Visual Feedback for Keyboard Navigation]
**Learning:** Using direct DOM manipulation (e.g., `e.currentTarget.style.transform`) in React event handlers to mirror hover effects for focus is fragile and can be overwritten by React's reconciliation.
**Action:** Prefer using React state (`useState`) to toggle CSS classes or inline styles for visual feedback on interactive elements (like `StatCard`) to ensure the UI state remains consistent with the DOM across re-renders.
