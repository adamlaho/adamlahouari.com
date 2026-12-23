import type { Metadata } from 'next';
import Link from 'next/link';
import { Field, Section } from '@/components/ui';
import { SoftwareHeader } from '@/components/software-header';
import { PolymorphAtlas } from '@/components/polymorph-atlas';
import { BenchmarkFigure } from '@/components/benchmark-figure';
import { CodeBlock } from '@/components/code-block';
import { CitationCard } from '@/components/citation-card';
import { citationsFor } from '@/lib/citations';
import { getPublication } from '@/lib/publications';
import { ACRIDINE_ERRORS, MODEL_ERRORS, MODEL_ERROR_MEAN, POLYMORPHS } from '@/lib/polymorphs';

export const metadata: Metadata = {
  title: 'MolCryst-MLIPs',
  description:
    'An open database of MACE potentials fine-tuned for ten polymorphic molecular crystals, with the DFT data they were trained on.',
  alternates: { canonical: '/software/molcryst' },
};

export const revalidate = 21600;

const paper = getPublication('molcryst-2026')!;

export default function Page() {
  return (
    <>
      <SoftwareHeader
        slug="molcryst"
        lead="Fine-tuned MACE potentials for ten molecular crystals, acridine included, open and ready to run with their DFT training data."
      />
      <Field><PolymorphAtlas /></Field>

      <Section title="Try it">
        <p className="text-lg">
          <Link href="/simulate" className="link">Run a simulation in your browser</Link>: molecular dynamics,
          relaxation or energies for any of the ten crystals.
        </p>
      </Section>
      <Section title="Accuracy">
        <p className="text-lg">
          Each compound has its own model, fine-tuned from MACE-MH-1. These are the mean absolute errors against
          DFT on structures held out from training.
        </p>
        <div className="mt-6 overflow-x-auto">
          <table className="w-full text-base">
            <thead className="text-left text-sm text-fg-muted">
              <tr>
                <th scope="col" className="font-normal pb-2 pr-4">Compound</th>
                <th scope="col" className="hidden sm:table-cell font-normal pb-2 px-4 text-right">Forms trained on</th>
                <th scope="col" className="font-normal pb-2 px-4 text-right">Energy (kJ/mol per atom)</th>
                <th scope="col" className="font-normal pb-2 pl-4 text-right">Force (kJ/mol/Å)</th>
              </tr>
            </thead>
            <tbody className="tabular-nums">
              {MODEL_ERRORS.map((m) => (
                <tr key={m.compound} className="border-t border-border">
                  <th scope="row" className="font-normal text-left py-2.5 pr-4">{m.compound}</th>
                  <td className="hidden sm:table-cell py-2.5 px-4 text-right">{POLYMORPHS.filter((p) => p.compound === m.compound).length}</td>
                  <td className="py-2.5 px-4 text-right">{m.energy.toFixed(3)}</td>
                  <td className="py-2.5 pl-4 text-right">{m.force.toFixed(3)}</td>
                </tr>
              ))}
              <tr className="border-t border-border">
                <th scope="row" className="font-normal text-left py-2.5 pr-4">
                  Acridine <Link href="/publications/acridine-2026" className="link text-sm">separate paper</Link>
                </th>
                <td className="hidden sm:table-cell py-2.5 px-4 text-right" />
                <td className="py-2.5 px-4 text-right">{ACRIDINE_ERRORS.energy.toFixed(3)}</td>
                <td className="py-2.5 pl-4 text-right">{ACRIDINE_ERRORS.force.toFixed(3)}</td>
              </tr>
              <tr className="border-t-2 border-fg font-semibold">
                <th scope="row" className="text-left py-2.5 pr-4">Mean of the nine</th>
                <td className="hidden sm:table-cell py-2.5 px-4 text-right" />
                <td className="py-2.5 px-4 text-right">{MODEL_ERROR_MEAN.energy.toFixed(3)}</td>
                <td className="py-2.5 pl-4 text-right">{MODEL_ERROR_MEAN.force.toFixed(3)}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="mt-4 text-sm text-fg-muted">
          Validation set, Table 2 of the paper. Reference: PBE-D4 in VASP, 650 eV cutoff. Acridine was added to
          the database later: its errors come from the repository, converted from 3.7 meV/atom and 8.3 meV/Å, and
          are not part of the mean.
        </p>
      </Section>

      <Field><BenchmarkFigure /></Field>

      <Section title="Download">
        <CodeBlock language="bash" filename="From GitHub" code={`git clone https://github.com/adamlaho/MolCryst.git`} />
        <div className="mt-5">
          <CodeBlock
            language="python" filename="From Hugging Face"
            code={`from huggingface_hub import snapshot_download

snapshot_download(repo_id="adamlaho/MolCryst")`}
          />
        </div>
      </Section>
      <Section title="First calculation">
        <CodeBlock
          language="python" filename="single_point.py"
          code={`from ase.io import read
from huggingface_hub import hf_hub_download
from mace.calculators import MACECalculator

model_path = hf_hub_download(
    repo_id="adamlaho/MolCryst",
    filename="models/acridine.model",
)

atoms = read("acridine_form_I.cif")
atoms.calc = MACECalculator(model_paths=model_path, device="cuda")

energy = atoms.get_potential_energy()  # eV
forces = atoms.get_forces()            # eV/A`}
        />
        <p className="mt-5">
          For molecular dynamics and cell optimisation, use the models through{' '}
          <Link href="/software/amlp" className="link">AMLP-Analysis</Link>.
        </p>
      </Section>
      <Section title="Cite it">
        <p className="mb-6">
          If you use the models or the data, please cite{' '}
          <Link href={`/publications/${paper.slug}`} className="link">the paper</Link>.
        </p>
        <CitationCard {...citationsFor(paper)} />
      </Section>
    </>
  );
}
