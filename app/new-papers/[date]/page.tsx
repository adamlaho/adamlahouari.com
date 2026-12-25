import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { PageHeader, Section } from '@/components/ui';
import { PaperList } from '@/components/paper-list';
import { PostText } from '@/components/paper-post';
import { getPapers, longDate } from '@/lib/papers';

type Props = { params: Promise<{ date: string }> };

export const revalidate = 1800;
export const generateStaticParams = () => [];

async function find(params: Props['params']) {
  const { date } = await params;
  const feed = await getPapers();
  const post = feed?.posts.find((p) => p.date === date);
  return feed && post ? { feed, post } : null;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const found = await find(params);
  if (!found) return {};
  return { title: found.post.title, alternates: { canonical: `/new-papers/${found.post.date}` } };
}

export default async function Page({ params }: Props) {
  const found = await find(params);
  if (!found) notFound();
  const { feed, post } = found;
  const papers = feed.papers.filter((p) => post.papers.includes(p.id));
  return (
    <>
      <PageHeader parent={{ href: '/new-papers', label: 'New papers' }} title={post.title} lead={longDate(post.date)} />
      <Section title="The post"><PostText post={post} papers={feed.papers} /></Section>
      {/* Papers are kept for two months; the post itself stays. */}
      {papers.length === post.papers.length && <Section title="Papers of the day"><PaperList papers={papers} /></Section>}
    </>
  );
}
