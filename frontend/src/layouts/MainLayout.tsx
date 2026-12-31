import { useState } from 'react';
import { Link, NavLink, Outlet } from 'react-router-dom';
import { Menu, X } from 'lucide-react';
import logoUrl from '@/assets/logo.svg';
import { CompareTray } from '@/components/compare/CompareTray';
import { ENV } from '@/constants/env';
import { FOOTER_LINKS, MAIN_NAV_ITEMS } from '@/constants/navigation';
import { cn } from '@/utilities/cn';

export function MainLayout() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="flex min-h-screen flex-col bg-[var(--color-bg)] text-[var(--color-text-primary)]">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-lg focus:bg-[var(--color-primary)] focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-white focus:shadow-md"
      >
        Skip to main content
      </a>
      <header className="sticky top-0 z-30 border-b border-[#E5E7EB] bg-white">
        <div className="mx-auto flex h-16 max-w-[1360px] items-center justify-between gap-4 px-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2.5">
            <img src={logoUrl} alt="UniGuide Pakistan" className="h-8 w-8" />
            <div>
              <span className="block text-base font-bold tracking-tight text-[#111827]">
                UniGuide Pakistan
              </span>
              <span className="block text-[11px] font-medium text-[#6B7280]">
                Higher Education Directory
              </span>
            </div>
          </Link>

          <nav aria-label="Primary" className="hidden items-center gap-1 xl:flex">
            {MAIN_NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                className={({ isActive }) =>
                  cn(
                    'rounded-md px-2 py-1.5 text-[13px] font-medium transition-colors',
                    isActive
                      ? 'bg-[#F0FDF4] text-[#14532D] font-semibold'
                      : 'text-[#4B5563] hover:bg-[#F8FAF9] hover:text-[#111827]',
                  )
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <button
            type="button"
            aria-label={mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={mobileMenuOpen}
            onClick={() => setMobileMenuOpen((prev) => !prev)}
            className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-[#D1D5DB] text-[#111827] hover:bg-[#F8FAF9] xl:hidden"
          >
            {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>

        {mobileMenuOpen && (
          <nav aria-label="Mobile" className="border-t border-[#E5E7EB] bg-white px-4 py-3 xl:hidden">
            <div className="flex flex-col gap-1">
              {MAIN_NAV_ITEMS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === '/'}
                  onClick={() => setMobileMenuOpen(false)}
                  className={({ isActive }) =>
                    cn(
                      'rounded-md px-3 py-2 text-sm font-medium',
                      isActive ? 'bg-[#F0FDF4] text-[#14532D] font-semibold' : 'text-[#4B5563] hover:bg-[#F8FAF9]',
                    )
                  }
                >
                  {item.label}
                </NavLink>
              ))}
            </div>
          </nav>
        )}
      </header>

      {ENV.ENABLE_PREVIEW_MODE && (
        <div
          role="region"
          aria-label="Development preview notice"
          className="border-b border-amber-300 bg-amber-50 px-4 py-2 text-center text-xs font-medium text-amber-950 sm:text-sm"
        >
          DEVELOPMENT PREVIEW — Data includes draft, unverified, historical and incomplete records. This is not official published university information.
        </div>
      )}

      <main
        id="main-content"
        tabIndex={-1}
        className="mx-auto w-full max-w-[1200px] flex-1 px-4 py-8 focus:outline-none sm:px-6 sm:py-10"
      >
        <Outlet />
      </main>

      <CompareTray />

      <footer className="border-t border-[#E5E7EB] bg-[#F8FAF9]">
        <div className="mx-auto flex max-w-[1200px] flex-col gap-4 px-4 py-6 text-sm text-[#4B5563] sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <div>
            <p className="font-semibold text-[#111827]">UniGuide Pakistan</p>
            <p className="text-xs text-[#6B7280]">
              Check current requirements with the university before applying.
            </p>
          </div>
          <div className="flex flex-wrap gap-5">
            {FOOTER_LINKS.map((link) => (
              <Link key={link.to} to={link.to} className="text-xs font-medium text-[#4B5563] hover:text-[#14532D] hover:underline">
                {link.label}
              </Link>
            ))}
          </div>
        </div>
      </footer>
    </div>
  );
}
