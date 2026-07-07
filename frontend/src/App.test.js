import { render, screen } from '@testing-library/react';
import App from './App';

test('renders sign in heading', () => {
  render(<App />);
  const headingElements = screen.getAllByText(/Sign in/i);
  expect(headingElements.length).toBeGreaterThan(0);
});
