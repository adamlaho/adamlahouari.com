import type { Metadata } from 'next';
import Link from 'next/link';
import { PageHeader, Section } from '@/components/ui';
import { SoftwareRow } from '@/components/software-row';
import { getSoftwareProjects } from '@/lib/software';

export const metadata: Metadata = {
  title: 'Software and data',
  description:
    'Open-source tools and data for machine-learned interatomic potentials: the AMLP pipeline and the MolCryst-MLIPs database.',
  alternates: { canonical: '/software' },
};

// Stars and last commit come live from GitHub.
export const revalidate = 21600;

export default async function Page() {
  const projects = await getSoftwareProjects();
  return (
    <>
      <PageHeader
        title="Software and data"
        lead="Everything needed to train a potential for a molecular crystal, or to use one that is already trained."
      />
      <Section title="Projects">
        {projects.map((p) => <SoftwareRow key={p.id} project={p} />)}
      </Section>
      <Section title="In the browser">
        <p className="text-lg">
          <Link href="/simulate" className="link">Run a simulation</Link> with the trained models, without
          installing anything.
        </p>
      </Section>
    </>
  );
}
