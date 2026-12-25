import type { MetadataRoute } from 'next';
import { SITE_URL } from '@/lib/site';
import { PUBLICATIONS } from '@/lib/publications';
import { RESEARCH, researchHref } from '@/lib/research';
import { EXPLAINED, explainedHref } from '@/lib/explained';
import { SOFTWARE_PROJECTS } from '@/lib/software';

export default function sitemap(): MetadataRoute.Sitemap {
  const routes = [
    '', '/about', '/research', ...RESEARCH.map((r) => researchHref(r.slug)),
    '/publications', ...PUBLICATIONS.filter((p) => p.slug).map((p) => `/publications/${p.slug}`),
    '/software', ...SOFTWARE_PROJECTS.map((p) => `/software/${p.slug}`),
    '/new-papers', ...EXPLAINED.map((e) => explainedHref(e.slug)), '/simulate', '/talks', '/cv', '/contact',
  ];

  return routes.map((route) => ({
    url: `${SITE_URL}${route}`,
    lastModified: new Date(),
    changeFrequency: route === '' ? 'weekly' : 'monthly',
    priority: route === '' ? 1 : 0.7,
  }));
}
