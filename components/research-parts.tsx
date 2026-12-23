import type { ReactNode } from 'react';
import Link from 'next/link';
import { Section } from './ui';
import { PublicationRow } from './publication-row';
import { getPublication, type PublicationRecord } from '@/lib/publications';
import { RESEARCH, researchHref, type ResearchArea } from '@/lib/research';

export const area = (slug: ResearchArea['slug']) => RESEARCH.find((r) => r.slug === slug)!;

/** Symbols of an equation, one line each. */
export function Where({ items }: { items: [ReactNode, string][] }) {
  return (
    <dl className="mt-4 grid grid-cols-[auto_minmax(0,1fr)] gap-x-5 gap-y-1.5 text-base font-sans">
      {items.map(([sym, text]) => (
        <div key={text} className="contents">
          <dt className="font-serif-display italic whitespace-nowrap">{sym}</dt>
          <dd className="text-fg-muted">{text}</dd>
        </div>
      ))}
    </dl>
  );
}

/** Papers for a topic, then the way to the next one. */
export function TopicEnd({ slug }: { slug: ResearchArea['slug'] }) {
  const papers = area(slug).papers.map(getPublication).filter((p): p is PublicationRecord => Boolean(p));
  const next = RESEARCH[(RESEARCH.findIndex((r) => r.slug === slug) + 1) % RESEARCH.length];
  return (
    <>
      <Section title="Papers">
        {papers.map((p) => <PublicationRow key={p.id} pub={p} />)}
      </Section>
      <Section title="Next topic">
        <Link href={researchHref(next.slug)} className="link text-xl">{next.title}</Link>
        <p className="mt-2 text-fg-muted">{next.summary}</p>
      </Section>
    </>
  );
}
