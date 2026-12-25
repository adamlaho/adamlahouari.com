import type { Metadata, Viewport } from 'next';
import type { ReactNode } from 'react';
import { ThemeProvider } from '@/components/theme-provider';
import { SkipToContent } from '@/components/skip-to-content';
import { Nav } from '@/components/nav';
import { Footer } from '@/components/footer';
import type { CommandEntry } from '@/components/command-menu';
import { LINKS, PROFILE, SITE_URL } from '@/lib/site';
import { PUBLICATIONS_BY_DATE } from '@/lib/publications';
import { TALKS_BY_DATE } from '@/lib/talks';
import { RESEARCH, researchHref } from '@/lib/research';
import { EXPLAINED, explainedHref } from '@/lib/explained';
import { SOFTWARE_PROJECTS } from '@/lib/software';
import '../styles/globals.css';

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: `${PROFILE.name}, computational chemist`,
    template: `%s | ${PROFILE.name}`,
  },
  description: PROFILE.description,
  openGraph: { siteName: PROFILE.name, type: 'website', locale: 'en_US' },
  twitter: { card: 'summary_large_image', creator: `@${PROFILE.twitterUser}` },
  robots: { index: true, follow: true },
  icons: { icon: '/favicon.ico' },
};

export const viewport: Viewport = {
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#ffffff' },
    { media: '(prefers-color-scheme: dark)', color: '#130821' },
  ],
};

const personJsonLd = {
  '@context': 'https://schema.org',
  '@type': 'Person',
  '@id': `${SITE_URL}/#person`,
  name: PROFILE.name,
  givenName: 'Adam',
  familyName: 'Lahouari',
  jobTitle: PROFILE.jobTitle,
  email: PROFILE.email,
  description: PROFILE.description,
  ...(PROFILE.portrait ? { image: `${SITE_URL}${PROFILE.portrait}` } : {}),
  affiliation: [
    {
      '@type': 'Organization',
      name: 'New York University, Tandon School of Engineering, Department of Chemical and Biomolecular Engineering',
    },
  ],
  alumniOf: [
    { '@type': 'CollegeOrUniversity', name: 'Sorbonne Université' },
    { '@type': 'CollegeOrUniversity', name: 'Université de Lille' },
    { '@type': 'CollegeOrUniversity', name: 'Jagiellonian University' },
  ],
  knowsAbout: [
    'Machine-learned interatomic potentials',
    'Molecular dynamics',
    'Density functional theory',
    'Molecular crystal polymorphism',
    'Computational chemistry',
  ],
  identifier: LINKS.orcid,
  url: SITE_URL,
  mainEntityOfPage: SITE_URL,
  // `sameAs` ties this site to the profiles that already rank for the name.
  sameAs: [
    LINKS.orcid, LINKS.scholar, LINKS.github, LINKS.linkedin, LINKS.twitter, LINKS.groupPage,
    'https://www.researchgate.net/profile/Adam-Lahouari',
  ],
};

/** Everything the site search can find. */
const ENTRIES: CommandEntry[] = [
  ...[
    ['Publications', '/publications'], ['New papers', '/new-papers'], ['Run a simulation', '/simulate'], ['Software and data', '/software'], ['Talks', '/talks'],
    ['CV', '/cv'], ['About', '/about'], ['Contact', '/contact'],
  ].map(([label, href]) => ({ group: 'Pages', label, href })),
  ...RESEARCH.map((r) => ({ group: 'Research', label: r.title, href: researchHref(r.slug) })),
  ...SOFTWARE_PROJECTS.map((p) => ({ group: 'Software', label: p.name, detail: p.tagline, href: `/software/${p.slug}` })),
  ...EXPLAINED.map((e) => ({ group: 'Explained', label: e.title, href: explainedHref(e.slug) })),
  ...PUBLICATIONS_BY_DATE.map((p) => ({
    group: 'Papers',
    label: p.title,
    detail: `${p.authors.slice(0, 6).join('; ')}${p.authors.length > 6 ? '; et al.' : ''} ${p.venueShort}, ${p.year}`,
    href: p.slug ? `/publications/${p.slug}` : '/publications',
  })),
  ...TALKS_BY_DATE.map((t) => ({
    group: 'Talks', label: t.title, detail: `${t.event}, ${t.year}`, href: `/talks#${t.id}`,
  })),
];

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(personJsonLd) }}
        />
      </head>
      {/* Browser extensions add attributes to <body> before React hydrates. */}
      <body suppressHydrationWarning>
        <ThemeProvider>
          <div className="min-h-screen flex flex-col">
            <SkipToContent />
            <Nav entries={ENTRIES} />
            <main id="main-content" className="flex-1">{children}</main>
            <Footer />
          </div>
        </ThemeProvider>
      </body>
    </html>
  );
}
