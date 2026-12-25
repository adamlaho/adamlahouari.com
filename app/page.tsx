import type { Metadata } from 'next';
import Link from 'next/link';
import { Container, Ext, Field, Portrait, Section } from '@/components/ui';
import { PolymorphAtlas } from '@/components/polymorph-atlas';
import { ExplainedList } from '@/components/explained-list';
import { PublicationRow } from '@/components/publication-row';
import { TopicThumb } from '@/components/topic-thumb';
import { SoftwareRow } from '@/components/software-row';
import { RESEARCH, researchHref } from '@/lib/research';
import { PAPERS } from '@/lib/publications';
import { getSoftwareProjects } from '@/lib/software';
import { citationsFor, getScholarMetrics } from '@/lib/scholar';
import { simulatorOnline } from '@/lib/simulator';
import { getPapers, longDate } from '@/lib/papers';
import { NEWS } from '@/lib/news';
import { LINKS } from '@/lib/site';

export const metadata: Metadata = { alternates: { canonical: '/' } };

// Re-fetch live Scholar and GitHub numbers twice a day.
export const revalidate = 43200;

export default async function HomePage() {
  const [software, metrics, simulator, feed] = await Promise.all([
    getSoftwareProjects(), getScholarMetrics(), simulatorOnline(), getPapers(),
  ]);
  const openAlex = metrics.source === 'openalex';

  return (
    <>
      <Field className="!pt-12 md:!pt-16 !pb-14">
        <h1 className="text-4xl md:text-5xl">Adam Lahouari</h1>
        <p className="mt-5 mb-12 text-lg md:text-xl leading-snug max-w-[46rem] text-field-fg/90">
          I build machine-learned potentials: models that give the forces between atoms at close to quantum
          accuracy, fast enough to simulate crystals, surfaces and reactions.
        </p>
        <PolymorphAtlas />
        {simulator && (
          <p className="mt-8">
            <Link href="/simulate" className="btn btn-primary">Run a simulation of these crystals</Link>
          </p>
        )}
        <p className="mt-4 text-sm text-field-muted">
          Acridine has its own study: <Link href="/research/polymorphs#acridine" className="link">see its free energies</Link>.
        </p>
      </Field>

      <Container className="py-14 md:py-20 grid md:grid-cols-[13rem_minmax(0,1fr)] gap-x-12 gap-y-8">
        <Portrait className="w-40 md:w-full aspect-[4/5]" sizes="(max-width: 768px) 160px, 208px" priority />
        <div>
          <div className="reading">
            <p>
              I am a postdoctoral associate in Phillip Rauscher’s group at NYU Tandon, working on machine-learned
              potentials for reactive chemistry. Before that I spent two years with Mark Tuckerman at NYU Chemistry on the
              polymorphs of molecular crystals, and I did my PhD at Sorbonne Université on reactive force
              fields for silver and gold nanoparticles.
            </p>
            <p>
              The common thread is making these models reliable, and making them quick enough to build that
              other groups can train their own.
            </p>
          </div>
          <div className="mt-7 flex flex-wrap gap-3">
            <Link href="/cv" className="btn btn-primary">Read my CV</Link>
            <a href={LINKS.email} className="btn">Email me</a>
            <Ext href={LINKS.github} className="btn">GitHub</Ext>
          </div>
          <p className="mt-6 text-sm text-fg-muted">
            {metrics.citations} citations and an h-index of {metrics.hIndex} on{' '}
            <Ext href={openAlex ? 'https://openalex.org' : LINKS.scholar}>
              {openAlex ? 'OpenAlex' : 'Google Scholar'}
            </Ext>
            .
          </p>
        </div>
      </Container>

      <Section title="Research" wide>
        <ul>
          {RESEARCH.map((r) => (
            <li key={r.slug} className="border-t border-border first:border-t-0 first:[&>a]:pt-0">
              <Link href={researchHref(r.slug)} className="group grid sm:grid-cols-[13rem_minmax(0,1fr)] gap-x-8 gap-y-4 py-6 items-center">
                <TopicThumb slug={r.slug} />
                <div>
                  <h3 className="text-xl text-accent group-hover:underline underline-offset-4 decoration-1">{r.title}</h3>
                  <p className="mt-2 max-w-[42rem]">{r.summary}</p>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      </Section>

      <Section title="Papers">
        {PAPERS.map((p) => (
          <PublicationRow key={p.id} pub={p} citations={citationsFor(metrics, p.scholarTitle ?? p.title)} />
        ))}
        <p className="mt-2">
          <Link href="/publications" className="link">All publications, with work in preparation</Link>
        </p>
      </Section>

      <Section title="Papers explained"><ExplainedList limit={1} /></Section>

      {feed && (
        <Section title="New papers in the field">
          <p className="text-sm text-fg-muted">{longDate(feed.posts[0].date)}</p>
          <h3 className="mt-1 text-lg font-semibold">
            <Link href="/new-papers" className="hover:text-accent hover:underline underline-offset-4 decoration-1">{feed.posts[0].title}</Link>
          </h3>
          <p className="mt-2">
            Collected every morning from arXiv, ChemRxiv and the journals. <Link href="/new-papers" className="link">Read the latest post</Link>
          </p>
        </Section>
      )}

      <Section title="Software">
        {software.map((p) => <SoftwareRow key={p.id} project={p} />)}
      </Section>

      <Section title="News">
        <ul>
          {NEWS.map((n) => (
            <li key={n.text} className="grid sm:grid-cols-[10rem_minmax(0,1fr)] gap-x-6 py-4 border-t border-border first:border-t-0 first:pt-0">
              <time dateTime={n.date} className="text-fg-muted">{n.label}</time>
              {n.href ? <Link href={n.href} className="hover:text-accent hover:underline underline-offset-4 decoration-1">{n.text}</Link> : n.text}
            </li>
          ))}
        </ul>
      </Section>
    </>
  );
}
