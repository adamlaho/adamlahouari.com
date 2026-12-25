/**
 * New papers, collected every morning by scripts/papers.py on GitHub and stored
 * on the `papers` branch of this repository.
 */
const SOURCE = 'https://raw.githubusercontent.com/adamlaho/adamlahouari.com/papers/papers.json';

export interface NewPaper {
  id: string;
  title: string;
  authors: string[];
  /** Authors left out of `authors`. */
  more: number;
  source: string;
  url: string;
  date: string;
  topic: string;
  /** Day it was found. */
  added: string;
  /** Sentence of the arXiv abstract; empty for the other sources. */
  summary: string;
  score: number;
}

export interface PaperPost {
  date: string;
  title: string;
  /** Paragraphs made of text and links to papers. */
  parts: (string | { paper: string })[][];
  papers: string[];
  by: 'pattern' | 'claude';
}

export interface PaperFeed {
  updated: string;
  posts: PaperPost[];
  papers: NewPaper[];
}

export async function getPapers(): Promise<PaperFeed | null> {
  try {
    const res = await fetch(SOURCE, { next: { revalidate: 1800 } });
    if (!res.ok) return null;
    const feed = (await res.json()) as PaperFeed;
    // Latest day first, and the closest match first within a day.
    feed.papers.sort((a, b) => b.added.localeCompare(a.added) || b.score - a.score);
    return feed.posts.length ? feed : null;
  } catch {
    return null;
  }
}

export const longDate = (iso: string) =>
  new Date(`${iso}T12:00:00Z`).toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
