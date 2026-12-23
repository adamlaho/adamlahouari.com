import type { Metadata } from 'next';
import Link from 'next/link';
import { Container, Ext, PageHeader, Portrait, Section } from '@/components/ui';
import { LINKS } from '@/lib/site';

export const metadata: Metadata = {
  title: 'About',
  description:
    'Adam Lahouari: from spectroscopy in Lille and Kraków to reactive force fields in Paris and machine-learned potentials in New York.',
  alternates: { canonical: '/about' },
};

const PATH = [
  { when: 'Since October 2026', what: 'Postdoctoral associate, NYU Tandon', who: 'Rauscher group, Department of Chemical and Biomolecular Engineering' },
  { when: '2024 to 2026', what: 'Postdoctoral researcher, NYU Chemistry', who: 'Tuckerman group', href: LINKS.groupPage },
  { when: '2021 to 2024', what: 'PhD in theoretical chemistry, Sorbonne Université', who: 'With Jean-Philip Piquemal and Johannes Richardi', href: 'https://theses.fr/2024SORUS223' },
  { when: '2019 to 2021', what: 'Master in Advanced Spectroscopy in Chemistry', who: 'Université de Lille and Jagiellonian University, Kraków' },
];

export default function Page() {
  return (
    <>
      <PageHeader title="About" />
      <Container className="pb-10 grid md:grid-cols-[minmax(0,22rem)_minmax(0,1fr)] gap-x-14 gap-y-10">
        <Portrait className="aspect-[4/5] w-full max-w-[22rem]" sizes="(max-width: 768px) 90vw, 352px" priority />
        <div className="reading">
          <p>
            I’m drawn to chemistry because it sits between the tangible and the abstract: molecules you can
            almost see, forces you have to imagine. What excites me most is building tools that predict how
            molecules behave without running thousands of expensive quantum calculations.
          </p>
          <p>
            Most of my time goes into code that runs molecular simulations: setting up density functional theory
            in CP2K or VASP, training potentials like MACE, running path-integral dynamics to capture quantum
            nuclear effects, and working out which data will teach a model the most. I think a lot about how to
            make these workflows reliable enough that other researchers can use them without becoming experts in
            every piece.
          </p>
          <p>
            I did my PhD at Sorbonne Université on reactive force fields for metallic nanoparticles, then moved
            to New York for a postdoc in Mark Tuckerman’s group, where I turned to machine learning and molecular
            crystals. Since October 2026 I have been in Phillip Rauscher’s group at NYU Tandon, where I combine
            reactive potentials with adaptive resolution simulations.
          </p>
          <p>
            I’m French, originally from outside Paris. Outside of research I train Brazilian Jiu-Jitsu most
            evenings; it is one of the few things that completely takes me out of my head. I also have a
            long-running interest in Japan, its literature, aesthetics and approach to craft.
          </p>
        </div>
      </Container>
      <Section title="Path">
        <ol>
          {PATH.map((p) => (
            <li key={p.when} className="grid sm:grid-cols-[11rem_minmax(0,1fr)] gap-x-6 py-4 border-t border-border first:border-t-0 first:pt-0">
              <span className="text-fg-muted">{p.when}</span>
              <span>
                <span className="font-semibold block">{p.what}</span>
                {p.href ? <Ext href={p.href}>{p.who}</Ext> : <span className="text-fg-muted">{p.who}</span>}
              </span>
            </li>
          ))}
        </ol>
        <p className="mt-6"><Link href="/cv" className="link">Full CV</Link></p>
      </Section>
    </>
  );
}
