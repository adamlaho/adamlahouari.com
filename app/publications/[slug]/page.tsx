import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { Ext, PageHeader, Section } from '@/components/ui';
import { CitationCard } from '@/components/citation-card';
import { PUBLICATIONS, getPublication } from '@/lib/publications';
import { citationsFor, fullAuthors } from '@/lib/citations';
import { RESEARCH, researchHref } from '@/lib/research';
import { LINKS, SITE_URL } from '@/lib/site';

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;

export const generateStaticParams = () =>
  PUBLICATIONS.filter((p) => p.slug).map((p) => ({ slug: p.slug! }));

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const pub = getPublication((await params).slug);
  if (!pub) return {};
  const names = fullAuthors(pub).map((n) => `${n.last}, ${n.first}`);
  const doi = pub.doiUrl?.startsWith('https://doi.org/') ? pub.doiUrl.slice(16) : undefined;
  // Highwire tags: what Google Scholar and reference managers read.
  const other: Record<string, string | string[]> = {
    citation_title: pub.title,
    citation_author: names,
    citation_publication_date: pub.date.replaceAll('-', '/'),
  };
  if (pub.journal) {
    const { name, volume, issue, first, last } = pub.journal;
    other.citation_journal_title = name;
    if (volume && issue && first && last) {
      Object.assign(other, { citation_volume: volume, citation_issue: issue, citation_firstpage: first, citation_lastpage: last });
    }
  }
  if (doi) other.citation_doi = doi;
  if (pub.arxivUrl) other.citation_arxiv_id = pub.arxivUrl.split('/').pop()!;
  if (pub.pdfUrl) other.citation_pdf_url = pub.pdfUrl;
  if (pub.type === 'thesis') other.citation_dissertation_institution = 'Sorbonne Université';
  return {
    title: pub.title,
    description: pub.summary?.[0],
    alternates: { canonical: `/publications/${pub.slug}` },
    openGraph: { type: 'article', title: pub.title, description: pub.summary?.[0] },
    other,
  };
}

export default async function Page({ params }: Props) {
  const pub = getPublication((await params).slug);
  if (!pub) notFound();
  const names = fullAuthors(pub);
  const cite = citationsFor(pub);
  const topics = RESEARCH.filter((r) => r.papers.includes(pub.id));
  const software = { 'amlp-2025': ['AMLP', '/software/amlp'], 'molcryst-2026': ['MolCryst', '/software/molcryst'] }[pub.id];

  const jsonLd = {
    '@context': 'https://schema.org',
    '@type': pub.type === 'thesis' ? 'Thesis' : 'ScholarlyArticle',
    headline: pub.title,
    author: names.map((n) => ({
      '@type': 'Person',
      name: `${n.first} ${n.last}`,
      ...(n.last === 'Lahouari' ? { '@id': `${SITE_URL}/#person`, identifier: LINKS.orcid } : {}),
    })),
    datePublished: pub.date,
    ...(pub.journal ? { isPartOf: { '@type': 'Periodical', name: pub.journal.name } } : {}),
    identifier: pub.doiUrl,
    url: `${SITE_URL}/publications/${pub.slug}`,
  };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <PageHeader
        parent={{ href: '/publications', label: 'Publications' }}
        title={<span className="block text-2xl md:text-3xl max-w-[34ch] leading-tight">{pub.title}</span>}
      >
        <p className="max-w-[46rem]">
          {names.map((n, i) => (
            <span key={`${n.last}${n.first}`}>
              {n.last === 'Lahouari' ? <strong>{n.first} {n.last}</strong> : `${n.first} ${n.last}`}
              {i < names.length - 1 && ', '}
            </span>
          ))}
        </p>
        <p className="mt-3 text-fg-muted"><em>{pub.venue}</em>{pub.specialIssue && <> Special issue “{pub.specialIssue}”.</>}</p>
        <div className="mt-7 flex flex-wrap gap-3">
          {pub.doiUrl && pub.type !== 'preprint' && (
            <Ext href={pub.doiUrl} className="btn btn-primary">
              {pub.type === 'thesis' ? 'Read on theses.fr' : 'Read at the journal'}
            </Ext>
          )}
          {pub.pdfUrl && (
            <Ext href={pub.pdfUrl} className={`btn ${pub.type === 'preprint' ? 'btn-primary' : ''}`}>Free PDF</Ext>
          )}
          {pub.arxivUrl && <Ext href={pub.arxivUrl} className="btn">arXiv page</Ext>}
        </div>
      </PageHeader>

      {pub.summary && (
        <Section title="In short">
          <div className="reading">{pub.summary.map((t) => <p key={t}>{t}</p>)}</div>
        </Section>
      )}
      {(topics.length > 0 || software) && (
        <Section title="Related">
          <ul className="space-y-2 text-lg">
            {topics.map((t) => (
              <li key={t.slug}><Link className="link" href={researchHref(t.slug)}>{t.title}</Link></li>
            ))}
            {software && <li><Link className="link" href={software[1]}>{software[0]}, the software</Link></li>}
          </ul>
        </Section>
      )}
      <Section title="Cite it">
        <CitationCard {...cite} />
      </Section>
    </>
  );
}
