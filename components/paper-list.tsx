"use client";

import { useState } from 'react';
import type { NewPaper } from '@/lib/papers';

const STEP = 20;

const shortDate = (iso: string) =>
  new Date(`${iso}T12:00:00Z`).toLocaleDateString('en-US', { month: 'long', day: 'numeric', timeZone: 'UTC' });

/** New papers with a topic filter, most recent day first and closest match first within a day. */
export function PaperList({ papers }: { papers: NewPaper[] }) {
  const [topic, setTopic] = useState<string | null>(null);
  const [limit, setLimit] = useState(STEP);
  const topics = [...new Set(papers.map((p) => p.topic))]
    .map((t) => [t, papers.filter((p) => p.topic === t).length] as const)
    .sort((a, b) => b[1] - a[1]);
  const shown = papers.filter((p) => !topic || p.topic === topic);
  const pick = (t: string | null) => { setTopic(t); setLimit(STEP); };

  return (
    <>
      <div className="flex flex-wrap gap-2 mb-8" role="group" aria-label="Topic">
        {[[null, papers.length] as const, ...topics].map(([t, n]) => (
          <button
            key={t ?? 'all'} type="button" onClick={() => pick(t)} aria-pressed={topic === t}
            className={`btn ${topic === t ? 'btn-primary' : ''}`}
          >
            {t ?? 'All'} <span className={topic === t ? '' : 'text-fg-muted'}>{n}</span>
          </button>
        ))}
      </div>
      {shown.slice(0, limit).map((p) => (
        <article key={p.id} className="py-6 border-t border-border first-of-type:border-t-0 first-of-type:pt-0">
          <h3 className="text-lg leading-snug font-semibold">
            <a href={p.url} target="_blank" rel="noopener noreferrer" className="hover:text-accent hover:underline underline-offset-4 decoration-1">
              {p.title}
            </a>
          </h3>
          <p className="mt-2 text-sm text-fg-muted">
            {p.authors.join(', ')}{p.more > 0 && ` and ${p.more} more`}
          </p>
          <p className="mt-1 text-sm"><em>{p.source}</em>, {shortDate(p.date)}</p>
          {p.summary && <p className="mt-3">{p.summary}</p>}
        </article>
      ))}
      {shown.length > limit && (
        <button type="button" className="btn mt-4" onClick={() => setLimit(limit + STEP)}>
          Show {Math.min(STEP, shown.length - limit)} more
        </button>
      )}
    </>
  );
}
