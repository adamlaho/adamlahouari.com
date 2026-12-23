import { Ext, PageHeader } from './ui';
import { getSoftwareProject } from '@/lib/software';

/** Title, live repository facts and links for one project. */
export async function SoftwareHeader({ slug, lead }: { slug: string; lead: string }) {
  const p = (await getSoftwareProject(slug))!;
  const facts = [
    p.language, p.license && `${p.license} license`,
    p.stars !== undefined && `${p.stars} GitHub stars`,
    p.lastCommit && `updated ${p.lastCommit}`,
  ].filter(Boolean);
  return (
    <PageHeader parent={{ href: '/software', label: 'Software and data' }} title={p.name} lead={lead}>
      <p className="text-sm text-fg-muted mb-5">{facts.join(', ')}</p>
      <div className="flex flex-wrap gap-3">
        <Ext href={p.githubUrl} className="btn btn-primary">Open on GitHub</Ext>
        {p.huggingFaceUrl && <Ext href={p.huggingFaceUrl} className="btn">Browse the models</Ext>}
      </div>
    </PageHeader>
  );
}
