"use client";

import { useEffect, useState } from 'react';
import { Container, Section } from '@/components/ui';
import { PublicationRow } from '@/components/publication-row';
import { PUBLICATIONS_BY_DATE, type PublicationRecord } from '@/lib/publications';
import { LINKS } from '@/lib/site';

const TOPICS: { label: string; tags: string[] }[] = [
  { label: 'Molecular crystals', tags: ['Molecular crystals', 'Polymorphs'] },
  { label: 'Machine-learned potentials', tags: ['MLIP', 'MACE', 'FeNNol', 'Reactive MLIP'] },
  { label: 'Free energy', tags: ['Free energy', 'REG-TI'] },
  { label: 'Nanoparticles', tags: ['Nanoparticles'] },
];

const GROUPS: { title: string; match: (p: PublicationRecord) => boolean }[] = [
  { title: 'Preprints', match: (p) => p.type === 'preprint' },
  { title: 'Journal articles', match: (p) => p.type === 'journal' },
  { title: 'Thesis', match: (p) => p.type === 'thesis' },
  { title: 'In preparation', match: (p) => p.type === 'in-prep' },
];

export function PublicationsList({ citations }: { citations: Record<string, number> }) {
  const [query, setQuery] = useState('');
  const [topic, setTopic] = useState('');

  // Filters live in the URL, so a filtered view can be shared.
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    setQuery(params.get('q') ?? '');
    setTopic(params.get('topic') ?? '');
  }, []);

  const update = (q: string, t: string) => {
    setQuery(q);
    setTopic(t);
    const params = new URLSearchParams();
    if (q) params.set('q', q);
    if (t) params.set('topic', t);
    window.history.replaceState(null, '', `/publications${params.size ? `?${params}` : ''}`);
  };

  const wanted = TOPICS.find((t) => t.label === topic)?.tags;
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  const found = PUBLICATIONS_BY_DATE.filter((p) => {
    if (wanted && !p.tags.some((t) => wanted.includes(t))) return false;
    const text = [p.title, p.venue, p.specialIssue ?? '', p.venueShort, ...p.authors, ...p.tags].join(' ').toLowerCase();
    return words.every((w) => text.includes(w));
  });

  return (
    <>
      <Container className="pb-4">
        <div className="flex flex-wrap gap-3" data-print="hide">
          <input
            type="search" value={query} onChange={(e) => update(e.target.value, topic)}
            placeholder="Title, author or journal" aria-label="Search publications"
            className="min-h-11 px-4 w-full sm:w-72 bg-bg border border-border rounded-[var(--radius-md)] placeholder:text-fg-muted"
          />
          <select
            value={topic} onChange={(e) => update(query, e.target.value)} aria-label="Topic"
            className="min-h-11 px-3 bg-bg border border-border rounded-[var(--radius-md)]"
          >
            <option value="">All topics</option>
            {TOPICS.map((t) => <option key={t.label}>{t.label}</option>)}
          </select>
        </div>
      </Container>
      {GROUPS.map(({ title, match }) => {
        const items = found.filter(match);
        return items.length ? (
          <Section key={title} title={title}>
            {items.map((p) => <PublicationRow key={p.id} pub={p} citations={citations[p.id]} />)}
          </Section>
        ) : null;
      })}
      {found.length === 0 && (
        <Container className="py-16">
          <p>
            No publication matches.{' '}
            <button type="button" className="link" onClick={() => update('', '')}>Clear the search</button>
          </p>
        </Container>
      )}
      <Container className="pt-6 flex flex-wrap gap-3">
        <a href="/publications.bib" download="lahouari-publications.bib" className="btn">Download all BibTeX</a>
        <a href={LINKS.scholar} target="_blank" rel="noopener noreferrer" className="btn">Google Scholar profile</a>
      </Container>
    </>
  );
}
