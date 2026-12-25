import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import { CodeBlock } from '@/components/code-block';
import { Equation } from '@/components/equation';
import { Where } from '@/components/research-parts';
import { Ext, Field, PageHeader, Section } from '@/components/ui';
import { EXPLAINED, explainedHref } from '@/lib/explained';

const POST = EXPLAINED.find((e) => e.slug === 'fine-tuning-e0')!;
const PAPER = 'https://doi.org/10.1038/s41524-026-02418-x';
const ARXIV = 'https://arxiv.org/abs/2606.12704';

export const metadata: Metadata = {
  title: POST.title,
  description: POST.summary,
  alternates: { canonical: explainedHref(POST.slug) },
  openGraph: { title: POST.title, description: POST.summary, type: 'article', images: [`/explained/${POST.slug}.jpg`] },
};

/** Table 1 of the paper: distance to the isolated-atom energy, in eV. */
const E0_ERRORS: [string, number, number][] = [
  ['H', 2.813, 0.181], ['C', 7.015, 0.299], ['N', 4.361, 0.473], ['O', 4.237, 0.680], ['F', 3.152, 0.396],
  ['P', 4.078, 0.141], ['S', 2.409, 0.351], ['Cl', 1.681, 0.163], ['Br', 1.139, 0.238], ['I', 0.431, 0.369],
];

/** Figure 10b, 963 training configurations: flagged structures at 50 GPa, in percent. */
const FLAGGED: [string, number][] = [
  ['Before fine-tuning', 10.0], ['Naive (all weights)', 34.4], ['LoRA', 57.4], ['Layer freezing', 73.6],
  ['Replay, original labels', 11.4], ['Replay, labels from the model', 8.6],
];

function Bar({ value, max, colour, digits = 1 }: { value: number; max: number; colour: string; digits?: number }) {
  return (
    <span className="flex items-center gap-3">
      <span className="block h-4 rounded-r-sm" style={{ width: `${(value / max) * 80}%`, background: colour }} />
      <span className="tabular-nums">{value.toFixed(digits)}</span>
    </span>
  );
}

function Mark({ ok }: { ok: boolean }) {
  return <span className={ok ? 'text-[#6fbcff]' : 'text-[#ff8fb0]'}>{ok ? 'held' : 'broke'}</span>;
}

const Caption = ({ children }: { children: ReactNode }) => (
  <figcaption className="mt-5 text-sm text-field-muted max-w-[46rem]">{children}</figcaption>
);

export default function Page() {
  return (
    <>
      <PageHeader parent={{ href: '/new-papers', label: 'New papers' }} title={POST.title} lead={POST.summary} />

      <Section title="The video">
        <video
          controls playsInline preload="none" poster={`/explained/${POST.slug}.jpg`} width={1080} height={1920}
          className="w-full max-w-[20rem] h-auto rounded-[var(--radius-lg)] bg-field"
        >
          <source src={`/explained/${POST.slug}.mp4`} type="video/mp4" />
        </video>
        <p className="mt-3 text-sm text-fg-muted">75 seconds, with captions. The voice is synthetic.</p>
      </Section>

      <Section title="In short">
        <div className="reading">
          <p>
            When a fine-tuned potential misbehaves, the usual reflex is to change the method: LoRA instead of full
            training, replay instead of LoRA. A <Ext href={PAPER}>new paper by Tompa and co-workers</Ext> tested these
            methods side by side in MACE, on five chemical systems. Its most useful message is about something else. The{' '}
            <strong>atomic reference energies</strong>, a line many of us fill in without thinking, can matter as much as
            the method.
          </p>
        </div>
      </Section>

      <Section title="What E₀ is">
        <div className="reading">
          <p>
            A potential like MACE does not learn the total energy from zero. It starts from the energy of each atom on its
            own, and learns what changes when the atoms come together:
          </p>
          <Equation latex="E = \sum_{Z} n_Z \, E_0^{Z} + E_{\mathrm{int}}(\mathbf{R})" />
          <Where
            items={[
              ['E', 'total energy of the structure'],
              [<>n<sub>Z</sub></>, 'number of atoms of element Z in the structure'],
              [<>E<sub>0</sub><sup>Z</sup></>, 'reference energy of one atom of element Z, alone in vacuum'],
              [<>E<sub>int</sub>(R)</>, 'the learned part, which depends on the atomic positions R: bonds, contacts and repulsion'],
            ]}
          />
          <p>
            The clean way to get E₀ is to run your DFT code on one isolated atom per element. The shortcut is to fit it
            on your data, by asking which energy per element best explains the total energies. This is what “average” does.
          </p>
          <p>
            The problem is easy to miss. The atoms in your data are already bonded. The fit has no way to know that, so it
            puts part of the bonding energy into E₀. A pretrained model already has that bonding in its learned part. Its
            two halves no longer agree, and training has to bend the learned part to repair the sum. Forces come only from
            that part, so they get worse too.
          </p>
        </div>
      </Section>

      <Field>
        <figure>
          <table className="w-full text-sm">
            <thead className="text-field-muted text-left align-bottom">
              <tr>
                <th scope="col" className="font-normal pb-3 pr-4">Element</th>
                <th scope="col" className="font-normal pb-3 w-[45%]">Average of the data (eV)</th>
                <th scope="col" className="font-normal pb-3 pl-4 w-[45%]">Corrected with the model (eV)</th>
              </tr>
            </thead>
            <tbody>
              {E0_ERRORS.map(([z, avg, est]) => (
                <tr key={z} className="border-t border-field-line">
                  <th scope="row" className="py-2 pr-4 text-left font-semibold">{z}</th>
                  <td className="py-2"><Bar value={avg} max={7.1} colour="#ff6f9c" /></td>
                  <td className="py-2 pl-4"><Bar value={est} max={7.1} colour="#6fbcff" /></td>
                </tr>
              ))}
            </tbody>
          </table>
          <Caption>
            Absolute difference from the energy of the isolated atom, for the SPICE dataset of organic and biological
            molecules. Data: Table 1 of Tompa et al. (CC BY 4.0).
          </Caption>
        </figure>
      </Field>

      <Section title="What it does to a crystal">
        <div className="reading">
          <p>
            For carbon the average is off by 7 eV, which is about two C–C bonds. The authors then took ice Ih, trained on
            only 25 structures, and ran dynamics for 250 ps at 100 K, and in a second test heated it from 50 to 800 K.
          </p>
        </div>
        <div className="mt-6 overflow-x-auto rounded-[var(--radius-lg)] bg-field text-field-fg p-5">
          <table className="w-full text-sm">
            <thead className="text-field-muted text-left">
              <tr>
                <th scope="col" className="font-normal pb-3 pr-4">Method</th>
                <th scope="col" className="font-normal pb-3 pr-4">Average, 100 K</th>
                <th scope="col" className="font-normal pb-3 pr-4">Average, heating</th>
                <th scope="col" className="font-normal pb-3 pr-4">Corrected, 100 K</th>
                <th scope="col" className="font-normal pb-3">Corrected, heating</th>
              </tr>
            </thead>
            <tbody>
              {['Naive (all weights)', 'LoRA, rank 4', 'Multihead replay'].map((m) => (
                <tr key={m} className="border-t border-field-line">
                  <th scope="row" className="py-3 pr-4 text-left font-semibold">{m}</th>
                  {[false, false, true, true].map((ok, i) => <td key={i} className="py-3 pr-4 font-semibold"><Mark ok={ok} /></td>)}
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-4 text-sm text-field-muted">“Broke” means distortions or broken bonds. Data: Table S1 of Tompa et al.</p>
        </div>
        <div className="reading mt-6">
          <p>
            Changing the method changed nothing. Changing E₀ changed everything. The authors also note that validation
            errors can look satisfactory in such cases, so the loss curve will not warn you.
          </p>
        </div>
      </Section>

      <Section title="The second trap">
        <div className="reading">
          <p>
            With E₀ under control, the method does matter, but only for some uses. For salt water, naive fine-tuning on
            96 structures already gives the right solvation shells. Then the authors gave the same kind of models 500 random
            small crystals to relax under pressure, and counted the results that make no physical sense, such as atoms on top
            of each other.
          </p>
        </div>
      </Section>

      <Field>
        <figure>
          <table className="w-full text-sm">
            <thead className="text-field-muted text-left">
              <tr>
                <th scope="col" className="font-normal pb-3 pr-4">Model</th>
                <th scope="col" className="font-normal pb-3 w-[65%]">Unphysical structures (%)</th>
              </tr>
            </thead>
            <tbody>
              {FLAGGED.map(([m, v], i) => (
                <tr key={m} className="border-t border-field-line">
                  <th scope="row" className="py-2.5 pr-4 text-left font-normal">{m}</th>
                  <td className="py-2.5"><Bar value={v} max={76} colour={i === 0 ? '#bcaacf' : i < 4 ? '#ff6f9c' : '#6fbcff'} /></td>
                </tr>
              ))}
            </tbody>
          </table>
          <Caption>
            Share of 500 structures flagged after relaxation at 50 GPa, for models trained on 963 configurations of aqueous NaCl.
            Data: Figure 10 of Tompa et al. (CC BY 4.0).
          </Caption>
        </figure>
      </Field>

      <Section title="What to think of it">
        <div className="reading">
          <p>
            <strong>What is strong.</strong> The paper tests behaviour, not only errors: dynamics, reaction barriers,
            structure searches. Many comparisons are repeated with three seeds. The new tools are in the public MACE code.
          </p>
          <p>
            <strong>“Stable” is a low bar.</strong> A run passes if no bond breaks and nothing distorts. Real ice melts at
            273 K, and these runs go to 800 K. The paper does not say whether the ice melted, so the test shows that the model
            does not explode, not that it is right. The table also does not say how many runs stand behind each mark.
          </p>
          <p>
            <strong>Only MACE.</strong> No other architecture was tested, and the authors include its developers. They say
            openly that the ranking may change elsewhere. The settings were chosen separately for each method, without an
            exhaustive search, so small gaps between methods should not be read as a ranking.
          </p>
          <p>
            <strong>Not a test for polymorphs.</strong> Ice is the only molecular crystal here. For forms of one compound, the
            composition is the same, so an error on E₀ cancels in the relative energies. The indirect damage to the learned
            part does not have to cancel, and polymorphs often differ by a few kJ/mol. That experiment is still to be done.
          </p>
        </div>
      </Section>

      <Section title="What to do">
        <div className="reading">
          <p>Before you blame the method, look at this line of your MACE command:</p>
        </div>
        <div className="mt-5" />
        <CodeBlock
          filename="E0s in MACE"
          language="bash"
          code={`# Your data and the foundation model use the same DFT settings:
--E0s foundation

# They differ, and you cannot compute isolated atoms:
--E0s estimated

# They differ, and you can: best option, one value per element, in eV
--E0s "{1: ..., 6: ..., 8: ...}"

# Avoid for fine-tuning:
--E0s average`}
        />
        <div className="reading mt-6">
          <p>
            Then start with naive fine-tuning, and check a real property, not only the errors. Use replay if the model will
            meet structures far from your data, for example in a structure search. It costs more, since the model also trains
            on the extra structures.
          </p>
        </div>
      </Section>

      <Section title="The paper">
        <p>
          T. L. Tompa, E. Varga-Umbrich, I. Batatia, A. M. Elena, N. Bernstein and G. Csányi, “Fine-tuning MLIP foundation
          models: a systematic study using MACE”, <em>npj Computational Materials</em>, 2026.{' '}
          <Ext href={PAPER}>Journal</Ext>, <Ext href={ARXIV}>arXiv</Ext>
        </p>
        <p className="mt-3 text-fg-muted text-sm max-w-[42rem]">
          The numbers come from version 2 on arXiv (11 December 2026). One author, G. Csányi, declares commercial interests in
          force fields. This post and its video were written with an AI model, Claude.
        </p>
      </Section>
    </>
  );
}
