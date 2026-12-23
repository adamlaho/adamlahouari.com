/**
 * MolCryst Lab, the Hugging Face Space in /simulator. The site embeds it when
 * Hugging Face says it exists and is not broken; until then /simulate explains
 * how to run the models at home.
 */
export const SIMULATOR = {
  repo: 'adamlaho/molcryst-lab',
  page: 'https://huggingface.co/spaces/adamlaho/molcryst-lab',
  embed: 'https://adamlaho-molcryst-lab.hf.space',
};

/** Part of the version this site was written for; an older upload is not shown. */
const NEEDS = 'viewer.html';

const DOWN = new Set(['BUILD_ERROR', 'RUNTIME_ERROR', 'CONFIG_ERROR', 'NO_APP_FILE', 'PAUSED', 'DELETING', 'STOPPED']);

export async function simulatorOnline(): Promise<boolean> {
  try {
    const res = await fetch(`https://huggingface.co/api/spaces/${SIMULATOR.repo}`, { next: { revalidate: 300 } });
    if (!res.ok) return false;
    const space = (await res.json()) as { runtime?: { stage?: string }; siblings?: { rfilename: string }[] };
    const stage = space.runtime?.stage;
    return Boolean(stage) && !DOWN.has(stage!) && Boolean(space.siblings?.some((f) => f.rfilename === NEEDS));
  } catch {
    return false;
  }
}
