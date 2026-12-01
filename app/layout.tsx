import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import { ThemeProvider } from '@/components/theme-provider';
import { SkipToContent } from '@/components/skip-to-content';
import { Nav } from '@/components/nav';
import { Footer } from '@/components/footer';
import { LINKS, PROFILE, SITE_URL } from '@/lib/site';
import '../styles/globals.css';

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: `${PROFILE.name} — Research Portfolio`,
    template: `%s — ${PROFILE.name}`,
  },
  description:
    'Postdoctoral associate at NYU Tandon (Rauscher Group) developing reactive machine-learned interatomic potentials and free energy methods for surfaces, interfaces and molecular crystals.',
  openGraph: {
    siteName: PROFILE.name,
    type: 'website',
    locale: 'en_US',
    url: SITE_URL,
  },
  twitter: {
    card: 'summary_large_image',
  },
  robots: {
    index: true,
    follow: true,
  },
  icons: {
    icon: '/favicon.ico',
  },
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
  description:
    'Postdoctoral associate at NYU Tandon (Rauscher Group) developing reactive machine-learned interatomic potentials and free energy methods for surfaces, interfaces and molecular crystals.',
  // Google uses `image` when deciding what to show alongside a person result.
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
  // `sameAs` is the strongest signal tying this site to the profiles that
  // already rank for the name — ORCID, Scholar, the NYU group page.
  sameAs: [
    LINKS.orcid,
    LINKS.scholar,
    LINKS.github,
    LINKS.linkedin,
    LINKS.twitter,
    LINKS.groupPage,
    'https://www.researchgate.net/profile/Adam-Lahouari',
  ],
};

export default function RootLayout({
  children,
}: {
  children: ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(personJsonLd) }}
        />
      </head>
      {/*
        Browser extensions inject attributes onto <body> before React
        hydrates (e.g. wd-tech="true"), which React reports as a hydration
        mismatch. This suppresses the warning for this element's own
        attributes only — one level deep — so genuine mismatches in the tree
        below are still reported.
      */}
      <body suppressHydrationWarning>
        <ThemeProvider>
          <div className="min-h-screen flex flex-col">
            <SkipToContent />
            <Nav />
            {children}
            <Footer />
          </div>
        </ThemeProvider>
      </body>
    </html>
  );
}
