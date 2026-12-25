/** Papers explained in a post, newest first. The text of each is in app/explained/<slug>/page.tsx. */
export interface Explained {
  slug: string;
  date: string;
  title: string;
  summary: string;
  /** Files in public/explained: <slug>.mp4 and <slug>.jpg */
  video?: { seconds: number };
}

export const EXPLAINED: Explained[] = [
  {
    slug: 'fine-tuning-e0',
    date: '2026-12-25',
    title: 'The setting that breaks your fine-tuned potential',
    summary:
      'Same model, same 25 structures of ice, three training methods. All of them break the crystal with one choice of atomic energies, and all of them hold with another.',
    video: { seconds: 75 },
  },
];

export const explainedHref = (slug: string) => `/explained/${slug}`;
