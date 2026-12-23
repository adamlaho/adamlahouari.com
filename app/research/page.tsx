import type { Metadata } from 'next';
import Link from 'next/link';
import { PageHeader, Section } from '@/components/ui';
import { TopicThumb } from '@/components/topic-thumb';
import { RESEARCH, researchHref } from '@/lib/research';

export const metadata: Metadata = {
  title: 'Research',
  description:
    'Reactive potentials at open interfaces, polymorphs of molecular crystals, automated training of machine-learned potentials, and metal nanocrystals.',
  alternates: { canonical: '/research' },
};

const METHODS = [
  ['Potentials', 'MACE, FeNNol, ReaxFF, fine-tuning of foundation models, active learning'],
  ['Quantum chemistry', 'DFT with VASP, CP2K, Gaussian and ORCA; CCSD(T) benchmarks'],
  ['Simulation', 'Molecular dynamics and path-integral molecular dynamics with ASE, i-PI, LAMMPS and Tinker-HP; adaptive resolution'],
  ['Free energies', 'Thermodynamic integration, metadynamics, umbrella sampling'],
];

export default function ResearchPage() {
  return (
    <>
      <PageHeader
        title="Research"
        lead="A potential is only useful if it can be trusted where nobody has checked it yet. I work on that problem in four settings."
      />
      <Section title="Topics" wide>
        <ul>
          {RESEARCH.map((r) => (
            <li key={r.slug} className="border-t border-border first:border-t-0 first:[&>a]:pt-0">
              <Link href={researchHref(r.slug)} className="group grid sm:grid-cols-[16rem_minmax(0,1fr)] gap-x-10 gap-y-5 py-8 items-center">
                <TopicThumb slug={r.slug} />
                <div>
                <h3 className="text-2xl text-accent group-hover:underline underline-offset-4 decoration-1">{r.title}</h3>
                <p className="mt-3 text-lg leading-normal max-w-[44rem]">{r.summary}</p>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      </Section>
      <Section title="Methods">
        <dl>
          {METHODS.map(([k, v]) => (
            <div key={k} className="grid sm:grid-cols-[12rem_minmax(0,1fr)] gap-x-6 py-4 border-t border-border first:border-t-0 first:pt-0">
              <dt className="font-semibold">{k}</dt>
              <dd className="text-fg-muted">{v}</dd>
            </div>
          ))}
        </dl>
      </Section>
    </>
  );
}
