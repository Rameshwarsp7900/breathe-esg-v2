import { render, screen } from '@testing-library/react';
import App from './App';

test('renders sign in heading', () => {
  render(<App />);
  const headingElement = screen.getByRole('heading', { name: /Sign in/i });
  expect(headingElement).toBeInTheDocument();
});
