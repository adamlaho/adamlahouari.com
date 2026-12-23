import { getRepoStats } from './github';

export interface SoftwareProject {
  id: string;
  slug: string;
  name: string;
  tagline: string;
  language: string;
  license?: string;
  /** "owner/name", used to pull live stars and last commit from GitHub. */
  repo?: string;
  stars?: number;
  lastCommit?: string;
  installCommand: string;
  githubUrl: string;
  huggingFaceUrl?: string;
}

/** Static description of each project; stars/last-commit are fetched live. */
export const SOFTWARE_PROJECTS: SoftwareProject[] = [
  {
    id: 'amlp',
    slug: 'amlp',
    name: 'AMLP',
    tagline:
      'A pipeline that takes structures to a trained, tested potential, with language-model agents on the steps that need judgement.',
    language: 'Python',
    license: 'MIT',
    repo: 'adamlaho/AMLP',
    installCommand: 'git clone https://github.com/adamlaho/AMLP.git',
    githubUrl: 'https://github.com/adamlaho/AMLP',
  },
  {
    id: 'molcryst',
    slug: 'molcryst',
    name: 'MolCryst',
    tagline:
      'Fine-tuned MACE potentials and DFT training data for polymorphic molecular crystals.',
    language: 'Python',
    repo: 'adamlaho/MolCryst',
    installCommand: 'git clone https://github.com/adamlaho/MolCryst.git',
    githubUrl: 'https://github.com/adamlaho/MolCryst',
    huggingFaceUrl: 'https://huggingface.co/adamlaho/MolCryst',
  },
];

/** Merge in live GitHub numbers; missing stats simply stay undefined. */
export async function getSoftwareProjects(): Promise<SoftwareProject[]> {
  return Promise.all(
    SOFTWARE_PROJECTS.map(async (project) => {
      if (!project.repo) return project;
      const stats = await getRepoStats(project.repo);
      if (!stats) return project;
      return {
        ...project,
        stars: stats.stars,
        lastCommit: stats.lastCommit,
        license: project.license ?? stats.license ?? undefined,
      };
    }),
  );
}

export async function getSoftwareProject(slug: string) {
  return (await getSoftwareProjects()).find((p) => p.slug === slug);
}
