const paths: Record<string, string> = {
  operate: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  devices: 'M3 6h12v12H3z M15 10l6-4v12l-6-4',
  traffic: 'M12 3v18 M3 12h18 M3 3h5v5H3z M16 16h5v5h-5z',
  simulation: 'M8 4l12 8-12 8z',
  ai: 'M8 3v3 M16 3v3 M8 18v3 M16 18v3 M3 8h3 M18 8h3 M3 16h3 M18 16h3 M6 6h12v12H6z M10 10h4v4h-4z',
  analytics: 'M4 3v18h17 M8 16v-5 M13 16V7 M18 16V4',
  page: 'M6 3h9l4 4v14H6z M14 3v5h5 M9 12h7 M9 16h7',
  menu: 'M4 6h16 M4 12h16 M4 18h16',
  close: 'M6 6l12 12 M18 6L6 18',
  chevron: 'M9 5l7 7-7 7',
  status: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18 M12 7v6 M12 16h.01',
  check: 'M4 12l5 5L20 6',
  action: 'M5 12h14 M13 6l6 6-6 6',
};

export function Icon({ name = 'page' }: { name?: string }) {
  return <svg className="ui-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false"><path d={paths[name] || paths.page} /></svg>;
}
