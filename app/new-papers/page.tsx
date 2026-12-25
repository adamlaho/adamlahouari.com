import type { Metadata } from 'next';
import Link from 'next/link';
import { PageHeader, Section } from '@/components/ui';
import { ExplainedList } from '@/components/explained-list';
import { PaperList } from '@/components/paper-list';
import { PostText } from '@/components/paper-post';
import { getPapers, longDate } from '@/lib/papers';

export const metadata: Metadata = {
  title: 'New papers',
  description: 'New papers on machine-learned potentials and molecular crystals, collected every day from arXiv, ChemRxiv and the journals.',
  alternates: { canonical: '/new-papers' },
};

export const revalidate = 1800;

export default async function Page() {
  const feed = await getPapers();
  const [latest, ...earlier] = feed?.posts ?? [];
  return (
    <>
      <PageHeader
        title="New papers"
        lead="What came out on machine-learned potentials, molecular crystals and the subjects around them. Updated every morning."
      />
      <Section title="Explained"><ExplainedList limit={5} /></Section>
      {!feed && (
        <Section title="Today"><p>The list cannot be loaded right now. Please try again in a few minutes.</p></Section>
      )}
      {feed && (
        <>
          <Section title={longDate(latest.date)}>
            <h3 className="text-2xl mb-5">{latest.title}</h3>
            <PostText post={latest} papers={feed.papers} />
          </Section>
          <Section title="All papers">
            <PaperList papers={feed.papers} />
          </Section>
          {earlier.length > 0 && (
            <Section title="Earlier posts">
              <ul>
                {earlier.slice(0, 30).map((p) => (
                  <li key={p.date} className="grid sm:grid-cols-[10rem_minmax(0,1fr)] gap-x-6 py-4 border-t border-border first:border-t-0 first:pt-0">
                    <time dateTime={p.date} className="text-fg-muted">{longDate(p.date).replace(/^\w+, /, '')}</time>
                    <Link href={`/new-papers/${p.date}`} className="hover:text-accent hover:underline underline-offset-4 decoration-1">{p.title}</Link>
                  </li>
                ))}
              </ul>
            </Section>
          )}
          <Section title="How it is made">
            <p>
              A program searches arXiv, ChemRxiv and the main journals each morning, and keeps the papers whose title and
              abstract match the topics above. It also writes the post{latest.by === 'claude' ? ' with an AI model, from the abstracts' : ''}.
              Nobody checks the result by hand, so a paper listed here is not a recommendation.
            </p>
          </Section>
        </>
      )}
    </>
  );
}
