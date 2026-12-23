import Link from 'next/link';
import type { SoftwareProject } from '@/lib/software';
import { Ext } from './ui';

export function SoftwareRow({ project }: { project: SoftwareProject }) {
  const facts = [
    project.language,
    project.license && `${project.license} license`,
    project.stars !== undefined && `${project.stars} GitHub stars`,
    project.lastCommit && `updated ${project.lastCommit}`,
  ].filter(Boolean);
  return (
    <article className="py-7 border-t border-border first:border-t-0 first:pt-0">
      <h3 className="text-xl wide">
        <Link href={`/software/${project.slug}`} className="hover:text-accent hover:underline underline-offset-4 decoration-1">
          {project.name}
        </Link>
      </h3>
      <p className="mt-2 max-w-[40rem]">{project.tagline}</p>
      <p className="mt-2 text-sm text-fg-muted">{facts.join(', ')}</p>
      <p className="mt-2 text-sm flex flex-wrap gap-x-5 gap-y-1">
        <Link href={`/software/${project.slug}`} className="link">Install and use</Link>
        <Ext href={project.githubUrl}>GitHub</Ext>
        {project.huggingFaceUrl && <Ext href={project.huggingFaceUrl}>Hugging Face</Ext>}
      </p>
    </article>
  );
}
