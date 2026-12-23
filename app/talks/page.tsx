import type { Metadata } from 'next';
import Link from 'next/link';
import { Ext, PageHeader, Section } from '@/components/ui';
import { TALKS_BY_DATE } from '@/lib/talks';

export const metadata: Metadata = {
  title: 'Talks',
  description:
    'Invited talks, contributed talks and posters by Adam Lahouari on machine-learned potentials, molecular crystals and nanoparticles.',
  alternates: { canonical: '/talks' },
};

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

const KIND = { Invited: 'Invited talk', Contributed: 'Talk', Poster: 'Poster', Seminar: 'Seminar' };

export default function Page() {
  const years = [...new Set(TALKS_BY_DATE.map((t) => t.year))];
  const count = (type: string) => TALKS_BY_DATE.filter((t) => t.type === type).length;
  return (
    <>
      <PageHeader
        title="Talks and posters"
        lead={`${count('Invited')} invited talks, ${count('Contributed')} contributed talks and ${count('Poster')} posters since 2022.`}
      />
      {years.map((year) => (
        <Section key={year} title={String(year)}>
          {TALKS_BY_DATE.filter((t) => t.year === year).map((t) => {
            const [, month, day] = t.date.split('-');
            // Only the precision that is documented is shown.
            const when = month ? `${day ? `${Number(day)} ` : ''}${MONTHS[Number(month) - 1]}` : null;
            return (
              <article key={t.id} id={t.id} className="py-5 border-t border-border first:border-t-0 first:pt-0 scroll-mt-24 target:bg-accent-soft">
                <h3 className="text-lg leading-snug font-semibold">{t.title}</h3>
                <p className="mt-1.5">
                  {KIND[t.type]} at {t.event}
                  {t.award && <strong className="text-accent">, {t.award}</strong>}
                </p>
                <p className="text-sm text-fg-muted">{[when, t.location].filter(Boolean).join(', ')}</p>
                {(t.paperUrl || t.doiUrl) && (
                  <p className="mt-1.5 text-sm">
                    {t.paperUrl && <Link className="link" href={t.paperUrl}>Related paper</Link>}
                    {t.doiUrl && <Ext href={t.doiUrl}>Abstract</Ext>}
                  </p>
                )}
              </article>
            );
          })}
        </Section>
      ))}
    </>
  );
}
