export interface ResearchArea {
  slug: 'amlp' | 'polymorphs' | 'reactive-interfaces' | 'nanocrystals';
  title: string;
  /** One or two sentences for index pages. */
  summary: string;
  /** Publication ids shown on the page. */
  papers: string[];
}

export const RESEARCH: ResearchArea[] = [
  {
    slug: 'reactive-interfaces',
    title: 'Reactions at open interfaces',
    summary:
      'Reactive potentials are expensive, and chemistry often happens in a small part of the box. I couple a fine-tuned potential to a cheap coarse model with H-AdResS, so the accurate model is used only where bonds break.',
    papers: ['hadress-inprep'],
  },
  {
    slug: 'polymorphs',
    title: 'Polymorphs of molecular crystals',
    summary:
      'The same molecule can pack in several ways, often within a few kJ/mol of each other. I fine-tune potentials that resolve those gaps, then compute free energies to rank the forms at real temperatures.',
    papers: ['acridine-2026', 'molcryst-2026', 'regti-inprep'],
  },
  {
    slug: 'amlp',
    title: 'Automated training of potentials',
    summary:
      'AMLP takes a crystal structure to a trained and tested potential in one pipeline. Language-model agents help choose the quantum code, write its inputs and convert its outputs.',
    papers: ['amlp-2025', 'molcryst-2026'],
  },
  {
    slug: 'nanocrystals',
    title: 'Metal nanocrystals and their coatings',
    summary:
      'My PhD work: reactive force field simulations of thiolate monolayers on silver, from flat surfaces to nanocrystals of 10 nm, and the size below which the metal core rearranges.',
    papers: ['reaxff-sam-2024', 'thesis-2024', 'gold-mlip-inprep'],
  },
];

export const researchHref = (slug: string) => `/research/${slug}`;
