import type { Metadata } from 'next';
import { Field, PageHeader, Section } from '@/components/ui';
import { HadressFigure } from '@/components/hadress-figure';
import { Equation } from '@/components/equation';
import { TopicEnd, Where, area } from '@/components/research-parts';

export const metadata: Metadata = {
  title: 'Reactions at open interfaces',
  description: area('reactive-interfaces').summary,
  alternates: { canonical: '/research/reactive-interfaces' },
};

export default function Page() {
  return (
    <>
      <PageHeader
        parent={{ href: '/research', label: 'Research' }}
        title="Reactions at open interfaces"
        lead="Use the accurate, expensive model where bonds break, and a simple one everywhere else."
      />
      <Field><HadressFigure /></Field>
      <Section title="The idea">
        <div className="reading">
          <p>
            In a flame front or at a surface, the chemistry happens in a thin region. The rest of the box
            supplies fresh molecules and carries the products away. A reactive machine-learned potential would
            spend most of its time on that quiet part.
          </p>
          <p>
            With Phillip Rauscher at NYU Tandon, I combine a fine-tuned potential with the Hamiltonian adaptive
            resolution scheme, H-AdResS. Molecules change description as they cross the box: full atomistic
            detail in the middle, simple beads in the reservoir, and a mixture in between.
          </p>
        </div>
      </Section>
      <Section title="How it is written">
        <div className="reading">
          <Equation latex="H = K + V^{\mathrm{int}} + \sum_{\alpha} \Big[ \lambda(\mathbf{R}_\alpha)\, V_\alpha^{\mathrm{AT}} + \big(1 - \lambda(\mathbf{R}_\alpha)\big)\, V_\alpha^{\mathrm{CG}} \Big]" />
          <Where
            items={[
              ['H', 'total energy of the system, which the method conserves'],
              ['K', 'kinetic energy'],
              [<>V<sup>int</sup></>, 'energy inside each molecule'],
              ['α', 'index running over the molecules'],
              [<>R<sub>α</sub></>, 'position of the centre of mass of molecule α'],
              ['λ', 'weight between 0 and 1, the curve in the figure'],
              [<>V<sub>α</sub><sup>AT</sup></>, 'interaction of molecule α in the atomistic model'],
              [<>V<sub>α</sub><sup>CG</sup></>, 'interaction of molecule α in the coarse model'],
            ]}
          />
          <p>
            This is the standard form for molecules that keep their identity. Reactions are the hard part: once
            bonds break and form, “molecule α” is no longer fixed. Making the scheme work for that case is the
            subject of the project, with combustion as the first application.
          </p>
        </div>
      </Section>
      <TopicEnd slug="reactive-interfaces" />
    </>
  );
}
