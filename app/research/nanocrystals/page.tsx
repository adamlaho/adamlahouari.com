import type { Metadata } from 'next';
import Link from 'next/link';
import { Field, PageHeader, Section } from '@/components/ui';
import { NanocrystalFigure } from '@/components/nanocrystal-figure';
import { TopicEnd, area } from '@/components/research-parts';

export const metadata: Metadata = {
  title: 'Metal nanocrystals and their coatings',
  description: area('nanocrystals').summary,
  alternates: { canonical: '/research/nanocrystals' },
};

export default function Page() {
  return (
    <>
      <PageHeader
        parent={{ href: '/research', label: 'Research' }}
        title="Metal nanocrystals and their coatings"
        lead="The smaller a crystal, the larger the share of its atoms at the surface. At some point the coating starts to reshape the metal."
      />
      <Field><NanocrystalFigure /></Field>
      <Section title="What we simulated">
        <div className="reading">
          <p>
            Silver nanoparticles are usually coated with thiolates, chains that bind to the metal through a
            sulfur atom. Describing that bond needs a model in which bonds can form and break, for tens of
            thousands of atoms. During my PhD with Jean-Philip Piquemal and Johannes Richardi I used the
            reactive force field ReaxFF for this.
          </p>
          <p>
            On flat Ag(111) the simulations give the (√7 × √7)R19.1° pattern known from experiment, with sulfur
            on top of silver atoms. On nanocrystals of up to 10 nm, only those{' '}
            <Link href="/publications/reaxff-silver-2024" className="link">smaller than 4 nm</Link> rearranged
            their core on their own.
          </p>
        </div>
      </Section>
      <Section title="Towards gold">
        <div className="reading">
          <p>
            A force field with a fixed form can only bend so far. I then moved to machine-learned potentials,
            using FeNNol to train a model for gold clusters and nanoparticles. That work is in preparation, and
            my later projects on training such models reliably grew out of it.
          </p>
        </div>
      </Section>
      <TopicEnd slug="nanocrystals" />
    </>
  );
}
