import type { Metadata } from 'next';
import Link from 'next/link';
import { Container, Ext, PageHeader, Section } from '@/components/ui';
import { CodeBlock } from '@/components/code-block';
import { SimulatorFrame } from '@/components/simulator-frame';
import { SIMULATOR, simulatorOnline } from '@/lib/simulator';

export const metadata: Metadata = {
  title: 'Run a simulation',
  description:
    'Run molecular dynamics, relaxations and energies on ten molecular crystals with the MolCryst-MLIPs potentials, from the browser.',
  alternates: { canonical: '/simulate' },
};

// Checks every five minutes whether the simulator is up.
export const revalidate = 300;

export default async function Page() {
  const online = await simulatorOnline();
  return (
    <>
      <PageHeader
        title="Run a simulation"
        lead="Choose one of ten molecular crystals, set a temperature, and watch it move with the potential trained for it. Nothing to install."
      />
      <Container>
        {online ? (
          <SimulatorFrame src={SIMULATOR.embed} />
        ) : (
          <div className="border-l-4 border-accent pl-5 py-1 max-w-[42rem]">
            <p className="text-lg font-semibold">The simulator is offline at the moment.</p>
            <p className="mt-1">You can still run the same models on your own computer, as shown below.</p>
          </div>
        )}
      </Container>
      <Section title="How it works">
        <div className="reading">
          <p>
            The calculation runs on a GPU at Hugging Face, with the models of{' '}
            <Link href="/software/molcryst" className="link">MolCryst</Link>. You can start from a structure of the
            training data or upload a crystal of the same compound, then download the trajectory and open it in
            OVITO.
          </p>
          <p>
            GPU time is shared and free, so each visitor gets a small amount per day. For more,{' '}
            <Ext href={SIMULATOR.page}>open it on Hugging Face</Ext> and sign in there.
          </p>
        </div>
      </Section>
      <Section title="Limits">
        <div className="reading">
          <p>
            Each model knows one compound, close to the crystals it was trained on. It does not describe
            reactions, mixtures or single molecules. Runs last a few picoseconds at most: enough to explore, not
            enough for a publication.
          </p>
        </div>
      </Section>
      <Section title="On your computer">
        <CodeBlock
          language="python" filename="nvt.py"
          code={`from ase import units
from ase.io import read, write
from ase.md.langevin import Langevin
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from huggingface_hub import hf_hub_download
from mace.calculators import MACECalculator

model = hf_hub_download("adamlaho/MolCryst", "models/acridine.model")
atoms = read("your_crystal.cif")
atoms.calc = MACECalculator(model_paths=model, device="cuda", head="Default")

MaxwellBoltzmannDistribution(atoms, temperature_K=300)
dyn = Langevin(atoms, 0.5 * units.fs, temperature_K=300, friction=0.01 / units.fs)
frames = []
dyn.attach(lambda: frames.append(atoms.copy()), interval=20)
dyn.run(2000)
write("trajectory.xyz", frames)`}
        />
      </Section>
    </>
  );
}
