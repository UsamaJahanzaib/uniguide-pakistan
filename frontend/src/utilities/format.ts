export function formatDate(isoOrDate: string | null | undefined): string {
  if (!isoOrDate) return 'Not stated';
  const d = new Date(isoOrDate);
  if (Number.isNaN(d.getTime())) return isoOrDate;
  return new Intl.DateTimeFormat('en-PK', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  }).format(d);
}

export function formatCurrency(amount: number, currency: string): string {
  return new Intl.NumberFormat('en-PK', {
    style: 'currency',
    currency: currency === 'USD' ? 'USD' : 'PKR',
    maximumFractionDigits: 0,
  }).format(amount);
}

const PROVINCE_LABELS: Record<string, string> = {
  ICT: 'Islamabad (ICT)',
  Punjab: 'Punjab',
  Sindh: 'Sindh',
  Khyber_Pakhtunkhwa: 'Khyber Pakhtunkhwa',
  Balochistan: 'Balochistan',
  Gilgit_Baltistan: 'Gilgit-Baltistan',
  AJK: 'Azad Jammu & Kashmir',
};

export function formatProvinceTerritory(value: string | null | undefined): string {
  if (!value) return 'Not stated';
  return PROVINCE_LABELS[value] ?? value.replace(/_/g, ' ');
}
