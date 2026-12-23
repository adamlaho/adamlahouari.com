import { OG_SIZE, ogImage } from '@/lib/og';
import { PUBLICATIONS, getPublication } from '@/lib/publications';

export const size = OG_SIZE;
export const contentType = 'image/png';
export const alt = 'Title of the paper over a map of crystal unit cells';

export const generateStaticParams = () =>
  PUBLICATIONS.filter((p) => p.slug).map((p) => ({ slug: p.slug! }));

export default async function Image({ params }: { params: Promise<{ slug: string }> }) {
  const pub = getPublication((await params).slug)!;
  return ogImage(pub.title, `Adam Lahouari${pub.authors.length > 1 ? ' and co-authors' : ''}, ${pub.venueShort} ${pub.year}`);
}
