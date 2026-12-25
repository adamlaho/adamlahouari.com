/** Short dated items for the home page, newest first. */
export interface NewsItem {
  date: string;
  label: string;
  text: string;
  href?: string;
}

export const NEWS: NewsItem[] = [
  {
    date: '2026-12', label: 'December 2026',
    text: 'The acridine polymorph paper is published in Crystal Growth & Design, in the special issue celebrating the career of Prof. Sally Price.',
    href: '/publications/acridine-2026',
  },
  {
    date: '2026-10', label: 'October 2026',
    text: 'Joined Phillip Rauscher’s group at NYU Tandon as a postdoctoral associate.',
  },
  {
    date: '2026-09', label: 'September 2026',
    text: 'MolCryst-MLIPs published in the Journal of Chemical Theory and Computation.',
    href: '/publications/molcryst-mlips-2026',
  },
  {
    date: '2025-07', label: 'July 2025',
    text: 'Best Poster Award at QSCP-XXVII in Paris, for automated potentials on acridine.',
    href: '/talks',
  },
];
