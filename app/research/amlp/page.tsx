import type { Metadata } from 'next';
import Link from 'next/link';
import { Field, PageHeader, Section } from '@/components/ui';
import { PipelineFigure } from '@/components/pipeline-figure';
import { Equation } from '@/components/equation';
import { TopicEnd, Where, area } from '@/components/research-parts';

export const metadata: Metadata = {
  title: 'Automated training of potentials',
  description: area('amlp').summary,
  alternates: { canonical: '/research/amlp' },
};

export default function Page() {
  return (
    <>
      <PageHeader
        parent={{ href: '/research', label: 'Research' }}
        title="Automated training of potentials"
        lead="AMLP, the Automated Machine Learning Pipeline, goes from a crystal structure to a potential that has been trained and tested."
      />
      <Field><PipelineFigure /></Field>
      <Section title="Why automate it">
        <div className="reading">
          <p>
            Training a potential is mostly careful bookkeeping around a few expert decisions: which quantum
            code, which functional, which structures. Groups often rebuild that chain with their own scripts,
            and the result is hard to reproduce.
          </p>
          <p>
            AMLP puts the chain in one place. The language-model agents advise and draft; the calculations, the
            data conversion and the tests are ordinary code that can be read and rerun.
          </p>
        </div>
      </Section>
      <Section title="What the training minimises">
        <div className="reading">
          <Equation latex="\mathcal{L} = \frac{1}{N} \sum_{i=1}^{N} \left[ \lambda_E \left( E_i^{\mathrm{DFT}} - E_i^{\mathrm{ML}} \right)^2 + \lambda_F \left\| \mathbf{F}_i^{\mathrm{DFT}} - \mathbf{F}_i^{\mathrm{ML}} \right\|^2 \right]" />
          <Where
            items={[
              ['L', 'the loss, the number that training makes small'],
              ['N', 'number of structures in the training set'],
              [<>E<sub>i</sub>, F<sub>i</sub></>, 'energy of structure i and the forces on its atoms, from DFT or from the model (ML)'],
              [<>λ<sub>E</sub>, λ<sub>F</sub></>, 'weights that set how much energies and forces count'],
            ]}
          />
        </div>
      </Section>
      <Section title="Use it">
        <p className="text-lg">
          AMLP is open source under the MIT license.{' '}
          <Link href="/software/amlp" className="link">Install it and run an example</Link>, or look at{' '}
          <Link href="/software/molcryst" className="link">MolCryst-MLIPs</Link>, the database it was used to build.
        </p>
      </Section>
      <TopicEnd slug="amlp" />
    </>
  );
}
