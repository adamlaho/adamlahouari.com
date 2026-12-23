import type { Metadata } from 'next';
import Link from 'next/link';
import { Ext, Field, Section } from '@/components/ui';
import { SoftwareHeader } from '@/components/software-header';
import { PipelineFigure } from '@/components/pipeline-figure';
import { CodeBlock } from '@/components/code-block';
import { CitationCard } from '@/components/citation-card';
import { citationsFor } from '@/lib/citations';
import { getPublication } from '@/lib/publications';

export const metadata: Metadata = {
  title: 'AMLP',
  description:
    'AMLP, the Automated Machine Learning Pipeline: from a crystal structure to a trained and tested machine-learned potential, with language-model agents.',
  alternates: { canonical: '/software/amlp' },
};

export const revalidate = 21600;

const paper = getPublication('amlp-2025')!;

export default function Page() {
  return (
    <>
      <SoftwareHeader
        slug="amlp"
        lead="From a crystal structure to a trained and tested potential, in one pipeline."
      />
      <Field><PipelineFigure /></Field>
      <Section title="Install">
        <CodeBlock
          language="bash" filename="Terminal"
          code={`git clone https://github.com/adamlaho/AMLP.git
cd AMLP
pip install -r requirements.txt

# only the language-model agents need a key
export OPENAI_API_KEY="your-api-key-here"`}
        />
      </Section>
      <Section title="Run">
        <CodeBlock
          language="bash" filename="Terminal"
          code={`$ python3 amlpt.py

# 1. AI-agent feedback (research summaries and reports)
# 2. Input generation (CP2K/VASP/Gaussian)
# 3. Output processing (extract forces, energies, coordinates)
# 4. ML potential dataset creation (JSON to MACE HDF5)
# 5. AIMD processing (JSON to CP2K AIMD inputs)

Batch-mode: which DFT code? (CP2K/VASP/Gaussian): cp2k
Path to file or directory: ./structures
Output directory: ./cp2k_inputs`}
        />
        <p className="mt-5">
          Once a potential is trained, AMLP-Analysis runs it: single points, geometry and cell optimisation, and
          molecular dynamics, with one configuration file per run.
        </p>
        <div className="mt-5">
          <CodeBlock language="bash" filename="Terminal" code="python3 amlpa.py structure.xyz config.yaml" />
        </div>
        <p className="mt-5">
          The <Ext href="https://github.com/adamlaho/AMLP#readme">README</Ext> covers every option.
        </p>
      </Section>
      <Section title="Cite it">
        <p className="mb-6">
          If AMLP helps your work, please cite{' '}
          <Link href={`/publications/${paper.slug}`} className="link">the paper</Link>.
        </p>
        <CitationCard {...citationsFor(paper)} />
      </Section>
    </>
  );
}
