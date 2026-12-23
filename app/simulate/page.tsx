import type { Metadata } from 'next';
import Link from 'next/link';
import { Container, Ext, PageHeader, Section } from '@/components/ui';
import { Equation } from '@/components/equation';
import { Where } from '@/components/research-parts';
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
            The calculation runs at Hugging Face, with the models of{' '}
            <Link href="/software/molcryst" className="link">MolCryst</Link>. You can start from a structure of the
            training data or upload a crystal of the same compound, then download the trajectory and open it in
            OVITO.
          </p>
          <p>
            The simulation starts at once on an ordinary processor and moves to a GPU when one is free. You see the
            motion while it is being computed, and you can heat or cool the crystal during the run. The models are
            run with <a href="https://arxiv.org/abs/2612.15932" className="link">TurboMACE</a>, whose forces are
            checked against the original MACE code.
          </p>
          <p>
            GPUs are shared and free, so each visitor can use one only a few times per day; after that, runs stay on
            the slower processor. For more,{' '}
            <Ext href={SIMULATOR.page}>open it on Hugging Face</Ext> and sign in there.
          </p>
        </div>
      </Section>
      <Section title="The RDF">
        <div className="reading">
          <p>
            After a dynamics run, the page shows the radial distribution function: how likely it is to find two
            atoms, or two molecules, at a given distance, compared with a random arrangement.
          </p>
          <Equation latex="g_{ab}(r) = \frac{n_{ab}(r)}{N_a \, \rho_b \, V_{\mathrm{shell}}(r)}, \qquad \rho_b = \frac{N_b}{V}" />
          <Where
            items={[
              [<>g<sub>ab</sub>(r)</>, 'RDF between atoms of type a and type b; it is 1 where there is no order'],
              [<>n<sub>ab</sub>(r)</>, 'number of a–b pairs at a distance close to r, averaged over the run'],
              [<>N<sub>a</sub>, N<sub>b</sub></>, 'number of atoms of each type in the cell'],
              [<>V<sub>shell</sub>(r)</>, 'volume of the thin spherical shell at distance r'],
              [<>ρ<sub>b</sub></>, 'average density of b atoms'],
              ['V', 'volume of the cell'],
            ]}
          />
          <p>
            The simulated crystal repeats itself in all directions, so distances beyond half the cell mostly
            compare the crystal with its own copies. The curve stops there, and the cell is repeated before the
            run to reach further.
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
