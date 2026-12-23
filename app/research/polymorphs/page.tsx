import type { Metadata } from 'next';
import Link from 'next/link';
import { Field, PageHeader, Section } from '@/components/ui';
import { PolymorphAtlas } from '@/components/polymorph-atlas';
import { TiFigure } from '@/components/ti-figure';
import { BenchmarkFigure } from '@/components/benchmark-figure';
import { AcridineFigure } from '@/components/acridine-figure';
import { Equation } from '@/components/equation';
import { TopicEnd, Where, area } from '@/components/research-parts';

export const metadata: Metadata = {
  title: 'Polymorphs of molecular crystals',
  description: area('polymorphs').summary,
  alternates: { canonical: '/research/polymorphs' },
};

export default function Page() {
  return (
    <>
      <PageHeader
        parent={{ href: '/research', label: 'Research' }}
        title="Polymorphs of molecular crystals"
        lead="One molecule, several crystals. Which form is stable decides how a drug dissolves or how long it keeps, and the energy gaps are tiny."
      />
      <Field><PolymorphAtlas /></Field>
      <Section title="The problem">
        <div className="reading">
          <p>
            In the map above, most forms of a compound sit within 2 kJ/mol of each other. The thermal energy at
            room temperature is 2.5 kJ/mol. A potential that is good on average can still put the forms in the
            wrong order.
          </p>
          <p>
            In <Link href="/publications/molcryst-mlips-2026" className="link">MolCryst-MLIPs</Link> we
            fine-tuned a foundation model separately for each of nine compounds and compared the results with
            three general models.
          </p>
        </div>
      </Section>
      <Field><BenchmarkFigure /></Field>
      <Section title="From energy to free energy">
        <div className="reading">
          <p>
            A lattice energy describes a crystal at rest. At real temperatures the molecules move, and that
            motion can change which form wins. To include it, I compute free energies by thermodynamic
            integration: start from a reference crystal whose free energy is known exactly, and turn it
            gradually into the real one.
          </p>
          <Equation latex="\Delta F = \int_0^1 \left\langle \frac{\partial U(\lambda)}{\partial \lambda} \right\rangle_{\!\lambda} \mathrm{d}\lambda" />
          <Where
            items={[
              ['ΔF', 'free energy difference between the reference and the real crystal'],
              ['λ', 'position along the path, 0 for the reference and 1 for the real crystal'],
              ['U(λ)', 'potential energy at that point of the path'],
              [<>⟨ ⟩<sub>λ</sub></>, 'average over a simulation run at that value of λ'],
            ]}
          />
          <p>
            Each average needs its own simulation, and the average can change very fast near one end of the
            path. Try it below on a case with an exact answer. With few points the error is large; making the
            path smoother is what the regularised version of the method (Reg-TI) is for.
          </p>
        </div>
      </Section>
      <Field><TiFigure /></Field>
      <Section title="Acridine" id="acridine">
        <div className="reading">
          <p>
            <Link href="/publications/acridine-2026" className="link">Acridine</Link> puts the whole approach
            to the test. It has many known forms, and we worked on it together with experimentalists who grow
            the crystals. The same study solves the structure of Form VIII and explains why some additives favour
            one form over another.
          </p>
          <p>
            Free energies from our potential place Form III just below Form II at 300 K, and the four metastable
            forms within 0.6 kJ/mol of each other. The two stable forms swap places near 290 K in the
            calculation; experiment puts that point at about 318 K.
          </p>
        </div>
      </Section>
      <Field><div className="overflow-x-auto"><AcridineFigure /></div></Field>
      <Section title="Try it">
        <p className="text-lg">
          <Link href="/simulate" className="link">Run a simulation</Link> of acridine or any of the other nine
          crystals in your browser.
        </p>
      </Section>
      <TopicEnd slug="polymorphs" />
    </>
  );
}
