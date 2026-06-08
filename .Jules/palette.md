## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2026-06-08 - [StatCard Accessibility and Interaction Refactor]
**Learning:** Interactive cards implemented as `div` with `onClick` are inaccessible to keyboard users and lack consistent visual feedback for focus. Refactoring them to semantic `button` elements and using React state for hover/focus ensures they are inclusive and reactive.
**Action:** Always use semantic `button` elements for interactive components and manage visual state (like elevation or shadows) with React `useState` to ensure consistency across input methods.
