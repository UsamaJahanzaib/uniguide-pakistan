export interface NavItem {
  label: string;
  to: string;
}

export const MAIN_NAV_ITEMS: readonly NavItem[] = [
  { label: 'Home', to: '/' },
  { label: 'Universities', to: '/universities' },
  { label: 'Degrees', to: '/programs' },
  { label: 'Compare', to: '/compare' },
  { label: 'Admissions', to: '/admissions' },
  { label: 'Fees', to: '/fees' },
  { label: 'Scholarships', to: '/scholarships' },
  { label: 'Career Guide', to: '/career-guide' },
  { label: 'Rankings', to: '/rankings' },
  { label: 'Merits', to: '/merits' },
  { label: 'About', to: '/methodology' },
] as const;

export const FOOTER_LINKS: readonly NavItem[] = [
  { label: 'Rankings', to: '/rankings' },
  { label: 'Merits', to: '/merits' },
  { label: 'Methodology', to: '/methodology' },
  { label: 'Corrections & Provenance', to: '/methodology#corrections' },
  { label: 'Privacy Policy', to: '/privacy' },
  { label: 'Contact', to: '/contact' },
] as const;
