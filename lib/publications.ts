/**
 * Real publication record, verified against Google Scholar, Crossref and arXiv.
 * Live citation counts come from lib/scholar.ts and are matched to these
 * entries by `scholarTitle` (see matchScholarCitations below).
 */

export type PublicationType = 'journal' | 'preprint' | 'thesis' | 'in-prep';

export interface PublicationRecord {
  id: string;
  /** Set when a dedicated detail page exists at /publications/<slug>. */
  slug?: string;
  title: string;
  /** Display form, e.g. "Lahouari, A." */
  authors: string[];
  /** Full citation line. */
  venue: string;
  /** Title of the special issue the paper belongs to. */
  specialIssue?: string;
  /** Badge label. */
  venueShort: string;
  year: number;
  /** ISO date used for sorting. */
  date: string;
  venueColor: 'accent' | 'muted';
  type: PublicationType;
  tags: string[];
  doiUrl?: string;
  arxivUrl?: string;
  pdfUrl?: string;
  /** Title as it appears on Google Scholar, for citation-count matching. */
  scholarTitle?: string;
  bibtex: string;
  /** Plain-language account for the paper's own page. */
  summary?: string[];
  /** Structured journal data for citation tags and generated references. No volume until the paper is in an issue. */
  journal?: { name: string; abbrev: string; volume?: string; issue?: string; first?: string; last?: string };
}

export const PUBLICATIONS: PublicationRecord[] = [
  {
    id: 'molcryst-2026',
    slug: 'molcryst-mlips-2026',
    summary: [
      'Two crystal forms of one molecule often differ by only a few kJ/mol. General-purpose potentials are not accurate enough to order them, so this paper fine-tunes the MACE-MH-1 foundation model separately for nine small organic crystals and releases the models as an open database.',
      'The reference data are PBE-D4 calculations on 65 crystal structures: full cell relaxations and ab initio molecular dynamics at several temperatures.',
      'Averaged over the nine systems, the fine-tuned models reproduce DFT relative lattice energies to 0.98 kJ/mol. They place the most stable form within 2 kJ/mol of the DFT minimum for all nine compounds; the best foundation model tested does so for six.',
    ],
    journal: { name: 'Journal of Chemical Theory and Computation', abbrev: 'J. Chem. Theory Comput.', volume: '22', issue: '17', first: '8783', last: '8796' },
    title:
      'MolCryst-MLIPs: A Machine-Learned Interatomic Potentials Database for Molecular Crystals',
    authors: [
      'Lahouari, A.',
      'Ai, S.',
      'Han, J.',
      'Hoffstadt, J.',
      'Hoellmer, P.',
      'Infante, C.',
      'Jain, P.',
      'Kadam, S.',
      'Martirossyan, M. M.',
      'McCune, A.',
      'Newton, H.',
      'Paul, S. J.',
      'Pena, W.',
      'Raghoonanan, J.',
      'Sahu, S.',
      'Tan, O.',
      'Vergara, A.',
      'Rogal, J.',
      'Tuckerman, M. E.',
    ],
    venue: 'Journal of Chemical Theory and Computation 2026, 22 (17), 8783–8796.',
    venueShort: 'JCTC',
    year: 2026,
    // Issue date not recorded here; month-level precision is enough for sorting.
    date: '2026-09',
    venueColor: 'accent',
    type: 'journal',
    tags: ['MLIP', 'MACE', 'Molecular crystals', 'Dataset'],
    arxivUrl: 'https://arxiv.org/abs/2604.13897',
    doiUrl: 'https://doi.org/10.1021/acs.jctc.6c00735',
    pdfUrl: 'https://arxiv.org/pdf/2604.13897',
    scholarTitle:
      'MolCryst-MLIPs: A Machine-Learned Interatomic Potentials Database for Molecular Crystals',
    bibtex: `@article{lahouari2026molcryst,
  title   = {MolCryst-MLIPs: A Machine-Learned Interatomic Potentials Database for Molecular Crystals},
  author  = {Lahouari, Adam and Ai, Shen and Han, Jihye and Hoffstadt, Jillian and Hoellmer, Philipp and Infante, Charlotte and Jain, Pulkita and Kadam, Sangram and Martirossyan, Maya M. and McCune, Amara and Newton, Hypatia and Paul, Shlok J. and Pena, Willmor and Raghoonanan, Jonathan and Sahu, Sumon and Tan, Oliver and Vergara, Andrea and Rogal, Jutta and Tuckerman, Mark E.},
  journal = {Journal of Chemical Theory and Computation},
  volume  = {22},
  number  = {17},
  pages   = {8783--8796},
  year    = {2026},
  publisher = {American Chemical Society},
  doi     = {10.1021/acs.jctc.6c00735}
}`,
  },
  {
    id: 'amlp-2025',
    slug: 'lahouari-amlp-2025',
    summary: [
      'Training a potential involves a long chain of steps: choose a quantum code, write its inputs, run it, convert the outputs, train, and test. AMLP joins them in one pipeline, with language-model agents helping on the steps that usually need expert judgement.',
      'It is tested on the polymorphs of acridine. Fine-tuning a foundation model gives mean absolute errors of about 1.7 meV/atom in energy and 7.0 meV/Å in forces.',
      'The resulting potential reproduces DFT geometries to better than 1 Å and stays stable in molecular dynamics, in both the NVE and NVT ensembles.',
    ],
    journal: { name: 'Journal of Chemical Theory and Computation', abbrev: 'J. Chem. Theory Comput.', volume: '22', issue: '1', first: '305', last: '317' },
    title:
      'Automated Machine Learning Pipeline: Large Language Models-Assisted Automated Data Set Generation for Training Machine-Learned Interatomic Potentials',
    authors: ['Lahouari, A.', 'Rogal, J.', 'Tuckerman, M. E.'],
    venue: 'Journal of Chemical Theory and Computation 2025, 22 (1), 305–317.',
    venueShort: 'JCTC',
    // Published online 26 Dec 2025; the print issue (vol 22, iss 1) is dated
    // 13 Jan 2026. Crossref's canonical `issued` date is the 2025 one.
    year: 2025,
    date: '2025-12-26',
    venueColor: 'accent',
    type: 'journal',
    tags: ['Automation', 'LLM', 'MACE', 'DFT', 'MLIP'],
    doiUrl: 'https://doi.org/10.1021/acs.jctc.5c01610',
    arxivUrl: 'https://arxiv.org/abs/2509.21647',
    pdfUrl: 'https://arxiv.org/pdf/2509.21647',
    scholarTitle:
      'Automated machine learning pipeline: Large language models-assisted automated data set generation for training machine-learned interatomic potentials',
    bibtex: `@article{lahouari2025amlp,
  title   = {Automated Machine Learning Pipeline: Large Language Models-Assisted Automated Data Set Generation for Training Machine-Learned Interatomic Potentials},
  author  = {Lahouari, Adam and Rogal, Jutta and Tuckerman, Mark E.},
  journal = {Journal of Chemical Theory and Computation},
  volume  = {22},
  number  = {1},
  pages   = {305--317},
  year    = {2025},
  publisher = {American Chemical Society},
  doi     = {10.1021/acs.jctc.5c01610}
}`,
  },
  {
    id: 'reaxff-sam-2024',
    slug: 'reaxff-silver-2024',
    summary: [
      'Thiolate molecules form an ordered layer on silver. This paper simulates that layer with a reactive force field, so bonds between sulfur and silver can form and break, first on flat Ag(111) and then on nanocrystals of up to 10 nm.',
      'On the flat surface the simulations give the (√7 × √7)R19.1° arrangement seen in experiment, with sulfur sitting on top of silver atoms.',
      'On nanocrystals, only particles smaller than 4 nm rearranged their metal core on their own. The spacing between sulfur atoms was similar on facets and edges.',
    ],
    journal: { name: 'The Journal of Physical Chemistry C', abbrev: 'J. Phys. Chem. C', volume: '128', issue: '3', first: '1193', last: '1201' },
    title:
      'ReaxFF Simulations of Self-Assembled Monolayers on Silver Surfaces and Nanocrystals',
    authors: ['Lahouari, A.', 'Piquemal, J.-P.', 'Richardi, J.'],
    venue: 'The Journal of Physical Chemistry C 2024, 128 (3), 1193–1201.',
    venueShort: 'JPC C',
    year: 2024,
    date: '2024-01-10',
    venueColor: 'accent',
    type: 'journal',
    tags: ['ReaxFF', 'Nanoparticles', 'Self-assembled monolayers', 'MD'],
    doiUrl: 'https://doi.org/10.1021/acs.jpcc.3c07098',
    arxivUrl: 'https://arxiv.org/abs/2307.10858',
    pdfUrl: 'https://arxiv.org/pdf/2307.10858',
    scholarTitle:
      'ReaxFF Simulations of Self-Assembled Monolayers On Silver Surfaces and Nanocrystals',
    bibtex: `@article{lahouari2024reaxff,
  title   = {ReaxFF Simulations of Self-Assembled Monolayers on Silver Surfaces and Nanocrystals},
  author  = {Lahouari, Adam and Piquemal, Jean-Philip and Richardi, Johannes},
  journal = {The Journal of Physical Chemistry C},
  volume  = {128},
  number  = {3},
  pages   = {1193--1201},
  year    = {2024},
  publisher = {American Chemical Society},
  doi     = {10.1021/acs.jpcc.3c07098}
}`,
  },
  {
    id: 'thesis-2024',
    slug: 'thesis-2024',
    summary: [
      'My doctoral thesis on reactive force fields for silver and gold nanoparticles coated with alkylthiolates, prepared at Sorbonne Université with Jean-Philip Piquemal and Johannes Richardi and defended on 27 September 2024.',
    ],
    title: 'Use of Reactive Force Fields for the Simulation of Metallic Nanoparticles',
    authors: ['Lahouari, A.'],
    venue: 'Ph.D. thesis, Sorbonne Université, Paris, 2024.',
    venueShort: 'Thesis',
    year: 2024,
    date: '2024-09-27',
    venueColor: 'muted',
    type: 'thesis',
    tags: ['ReaxFF', 'Nanoparticles', 'MD'],
    doiUrl: 'https://theses.fr/2024SORUS223',
    scholarTitle: 'Use of reactive force fields for the simulation of metallic nanoparticles',
    bibtex: `@phdthesis{lahouari2024thesis,
  title  = {Use of Reactive Force Fields for the Simulation of Metallic Nanoparticles},
  author = {Lahouari, Adam},
  school = {Sorbonne Universit\\'e},
  year   = {2024}
}`,
  },
  {
    id: 'acridine-2026',
    slug: 'acridine-2026',
    summary: [
      'Acridine is a small rigid molecule with an unusually large number of crystal forms. This paper combines crystal growth experiments, crystal structure prediction and free energy calculations to map them, and solves the previously unknown structure of Form VIII, grown from the melt.',
      'Topological structure prediction recovers all seven known unsolvated forms with determined structures. Anharmonic free energies from a fine-tuned potential reproduce the observed order of stability and show that the landscape is shallow.',
      'Additives in the crystal can favour one form over another. That preference follows the energy cost of substituting the additive into each crystal, and the similarity between the packing of the additive and that of acridine.',
    ],
    journal: { name: 'Crystal Growth & Design', abbrev: 'Cryst. Growth Des.' },
    title:
      'The Acridine Polymorph Landscape: Characterization and Selective Control by Additives',
    authors: [
      'Lahouari, A.',
      'Zhou, H.',
      'Galanakis, N.',
      'Kilgour, M.',
      'Kuroshima, D.',
      'Han, J.',
      'Kahr, B.',
      'Tuckerman, M. E.',
      'Shtukenberg, A. G.',
      'Rogal, J.',
    ],
    venue: 'Crystal Growth & Design 2026, published online 25 December 2026.',
    specialIssue: 'Theory Meets Experiment in Molecular Crystals: Celebrating the Career of Prof. Sally Price FRS',
    venueShort: 'CGD',
    year: 2026,
    date: '2026-12-25',
    venueColor: 'accent',
    type: 'journal',
    tags: ['Polymorphs', 'Free energy', 'REG-TI', 'Additives', 'MACE'],
    arxivUrl: 'https://arxiv.org/abs/2610.37597',
    doiUrl: 'https://doi.org/10.1021/acs.cgd.6c01638',
    pdfUrl: 'https://arxiv.org/pdf/2610.37597',
    scholarTitle:
      'The Acridine Polymorph Landscape: Characterization and Selective Control by Additives',
    bibtex: `@article{lahouari2026acridine,
  title   = {The Acridine Polymorph Landscape: Characterization and Selective Control by Additives},
  author  = {Lahouari, Adam and Zhou, Hengyu and Galanakis, Nikolaos and Kilgour, Michael and Kuroshima, Daisuke and Han, Jihye and Kahr, Bart and Tuckerman, Mark E. and Shtukenberg, Alexander G. and Rogal, Jutta},
  journal = {Crystal Growth \\& Design},
  year    = {2026},
  publisher = {American Chemical Society},
  doi     = {10.1021/acs.cgd.6c01638},
  note    = {Special issue \`\`Theory Meets Experiment in Molecular Crystals: Celebrating the Career of Prof. Sally Price FRS''}
}`,
  },
  {
    id: 'gold-mlip-inprep',
    title: 'Interatomic Machine Learning Potential for Gold Clusters and Nanoparticles Simulations',
    authors: ['Lahouari, A.', 'Plé, T.', 'Richardi, J.', 'Piquemal, J.-P.'],
    venue: 'In preparation.',
    venueShort: 'In prep.',
    year: 2026,
    date: '2026',
    venueColor: 'muted',
    type: 'in-prep',
    tags: ['MLIP', 'FeNNol', 'Nanoparticles'],
    bibtex: '',
  },
  {
    id: 'regti-inprep',
    title:
      'Three-Step Regularized Thermodynamic Integration for the Polymorphs of Flexible Molecular Crystals with Fine-Tuned Machine-Learned Potentials',
    authors: ['Lahouari, A.', 'Correa, G.', 'Han, J.', 'Rogal, J.', 'Tuckerman, M. E.'],
    venue: 'In preparation.',
    venueShort: 'In prep.',
    year: 2026,
    date: '2026',
    venueColor: 'muted',
    type: 'in-prep',
    tags: ['Free energy', 'REG-TI', 'Molecular crystals'],
    bibtex: '',
  },
  {
    id: 'cohbe-inprep',
    title: 'Dual Grotthuss Pathways and High Ionic Conductivity in Imidazole–Formic Acid Mixtures',
    authors: ['Correa, G. B.', 'Muñoz, M.', 'Lahouari, A.', 'Chen, M. S.', 'Gurkan, B.', 'Tuckerman, M. E.'],
    venue: 'In preparation.',
    venueShort: 'In prep.',
    year: 2026,
    date: '2026',
    venueColor: 'muted',
    type: 'in-prep',
    tags: ['Proton transfer', 'PIMD', 'Electrolytes'],
    bibtex: '',
  },
  {
    id: 'hadress-inprep',
    title:
      'Hamiltonian Adaptive Resolution Simulations with Fine-Tuned Machine-Learned Potentials for Combustion',
    authors: ['Lahouari, A.', 'Rauscher, P. M.'],
    venue: 'In preparation.',
    venueShort: 'In prep.',
    year: 2026,
    date: '2026',
    venueColor: 'muted',
    type: 'in-prep',
    tags: ['H-AdResS', 'Reactive MLIP', 'Combustion'],
    bibtex: '',
  },
];

/** Newest first. */
export const PUBLICATIONS_BY_DATE = [...PUBLICATIONS].sort((a, b) =>
  b.date.localeCompare(a.date),
);

/** Everything except the thesis and work in preparation — what "publications" normally means on a CV. */
export const PAPERS = PUBLICATIONS_BY_DATE.filter(
  (p) => p.type !== 'thesis' && p.type !== 'in-prep',
);

/** Manuscripts in preparation, listed separately on the CV. */
export const IN_PREP = PUBLICATIONS_BY_DATE.filter((p) => p.type === 'in-prep');

export const PEER_REVIEWED = PAPERS.filter((p) => p.type === 'journal');

/** "Lahouari, A.; Rogal, J.; Tuckerman, M. E." with et-al truncation. */
export function formatAuthors(authors: string[], max = 8): string {
  if (authors.length <= max) return authors.join('; ');
  return `${authors.slice(0, max).join('; ')}; et al.`;
}

/** "doi.org/10.1021/…" — a URL short enough to print inside a CV entry. */
export function shortLink(url: string): string {
  return url.replace(/^https?:\/\//, '').replace(/\/$/, '');
}

export const getPublication = (idOrSlug: string) =>
  PUBLICATIONS.find((p) => p.id === idOrSlug || p.slug === idOrSlug);

export function allBibtex(): string {
  return PUBLICATIONS_BY_DATE.filter((p) => p.bibtex)
    .map((p) => p.bibtex)
    .join('\n\n');
}
