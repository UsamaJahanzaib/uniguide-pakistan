import { Component, type ReactNode } from 'react';
import { Button } from '@/components/ui/Button';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch() {
    // Structured client error reporting hook can be attached here
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex min-h-screen items-center justify-center bg-[#F4F6F5] p-6">
          <div className="max-w-md rounded-xl border border-[#E5E7EB] bg-white p-8 text-center shadow-sm">
            <h1 className="text-xl font-bold text-[#111827]">Something went wrong</h1>
            <p className="mt-2 text-sm text-[#4B5563]">
              An unexpected interface error occurred. Reload the page to continue.
            </p>
            <Button className="mt-5" onClick={() => window.location.reload()}>
              Reload application
            </Button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
