import { render, screen } from '@testing-library/react';
import App from './App';

test('renders login page', () => {
  render(<App />);
  const signinElements = screen.getAllByText(/Sign in/i);
  expect(signinElements.length).toBeGreaterThan(0);
});
