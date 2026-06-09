## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-05-16 - [Keyboard Accessibility for Dashboard Cards]
**Learning:** Dashboard `StatCard` components were interactive but not keyboard-focusable as they used `div` elements with direct DOM style manipulation. This bypassed the natural tab order and focus-visible states.
**Action:** Refactor interactive containers to semantic `button` elements with `type="button"`. Use React state (`useState`) to synchronize hover and focus styles, ensuring users with assistive technology receive the same visual cues as mouse users.
