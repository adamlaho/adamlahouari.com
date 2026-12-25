import type { Metadata } from 'next';
import { PageHeader } from '@/components/ui';
import { PublicationsList } from './publications-client';
import { PAPERS, PEER_REVIEWED, PUBLICATIONS } from '@/lib/publications';
import { getScholarMetrics, citationsFor } from '@/lib/scholar';

export const metadata: Metadata = {
  title: 'Publications',
  description:
    'Papers and preprints by Adam Lahouari on machine-learned interatomic potentials, molecular crystals, and reactive force fields for metallic nanoparticles.',
  alternates: { canonical: '/publications' },
};

// Literal required by Next; keep in step with SCHOLAR_TTL_SECONDS in lib/scholar.ts.
export const revalidate = 43200;

export default async function Page() {
  const metrics = await getScholarMetrics();
  const citations: Record<string, number> = {};
  for (const pub of PUBLICATIONS) {
    const count = citationsFor(metrics, pub.scholarTitle ?? pub.title);
    if (count !== undefined) citations[pub.id] = count;
  }
  const preprints = PAPERS.length - PEER_REVIEWED.length;

  return (
    <>
      <PageHeader
        title="Publications"
        lead={`${PEER_REVIEWED.length} journal articles, ${preprints ? `${preprints} ${preprints === 1 ? 'preprint' : 'preprints'}, ` : ''}a doctoral thesis and work in preparation.`}
      />
      <PublicationsList citations={citations} />
    </>
  );
}
