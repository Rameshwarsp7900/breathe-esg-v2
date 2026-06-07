## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-06-07 - [Keyboard Accessible StatCards]
**Learning:** Dashboard StatCards were implemented as clickable `div`s, making them unreachable via keyboard and missing focus indicators. Refactoring them to semantic `button` elements (with `type="button"`) and using React state for hover/focus ensures consistent visual feedback and full keyboard navigability.
**Action:** Prefer semantic `button` tags for all interactive "card" components. Reset default button styles (textAlign, fontFamily) to maintain card-like appearance while gaining native accessibility benefits.
