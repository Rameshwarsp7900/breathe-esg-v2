## 2025-05-15 - [Improving Chatbot Accessibility]
**Learning:** Found that several interactive elements in the `ChatbotWidget` (toggle button, settings, close button, and message input) were missing ARIA labels and focus states. This pattern likely exists in other icon-only buttons across the app.
**Action:** Always ensure icon-only buttons have an `aria-label` and that hover-based visual feedback (like scaling) is also triggered by `onFocus` for keyboard accessibility.

## 2025-05-16 - [Focus State Visibility on Dynamic Backgrounds]
**Learning:** Standard focus outlines often lack contrast when applied to cards with varying background colors. Using a multi-layered `box-shadow` (an inner ring matching the element's background followed by an outer high-contrast ring) ensures the focus state is visible regardless of the container's color.
**Action:** Use the pattern `box-shadow: 0 0 0 2px var(--bg-card), 0 0 0 4px var(--indigo)` for focus rings on interactive cards, and ensure `--bg-card` is scoped to the component's background.
