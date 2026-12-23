"use client";

import { useState } from 'react';

const STAGES = [
  {
    name: 'Structure', short: 'CIF or XYZ',
    text: 'Start from a crystal structure file. AMLP reads CIF and XYZ, builds supercells and prepares sets of starting configurations.',
  },
  {
    name: 'Inputs', short: 'With agents',
    text: 'Agents gather experimental context, discuss the level of theory and give advice for each quantum code. A supervisor agent merges their reports. AMLP then writes the inputs for Gaussian, VASP or CP2K; the repository also has ORCA and Psi4 modules.',
  },
  {
    name: 'Quantum data', short: 'Energies, forces',
    text: 'After the calculations run, AMLP reads the outputs and extracts energies, forces and coordinates, for relaxations and for ab initio molecular dynamics.',
  },
  {
    name: 'Data set', short: 'JSON to HDF5',
    text: 'The extracted data become a training set that MACE reads directly.',
  },
  {
    name: 'Training', short: 'MACE',
    text: 'A MACE foundation model is fine-tuned on the new data. On acridine this gave errors of about 1.7 meV/atom in energy and 7.0 meV/Å in forces.',
  },
  {
    name: 'Tests', short: 'AMLP-Analysis',
    text: 'The potential is run in geometry and cell optimisation and in molecular dynamics. Radial distribution functions, coordination numbers and energy drift show whether it can be trusted.',
  },
];

/** The six stages of AMLP, in order. */
export function PipelineFigure() {
  const [at, setAt] = useState(1);
  return (
    <figure>
      <ol className="grid sm:grid-cols-3 lg:grid-cols-6">
        {STAGES.map((s, i) => (
          <li key={s.name} className="relative">
            <button
              type="button" onClick={() => setAt(i)} aria-pressed={at === i}
              className={`w-full h-full text-left px-4 py-4 border-t-4 ${
                i === at ? 'border-field-accent bg-white/8' : i < at ? 'border-field-muted' : 'border-field-line'
              }`}
            >
              <span className={`block font-semibold ${i === at ? '' : 'text-field-muted'}`}>{i + 1}. {s.name}</span>
              <span className="block text-sm text-field-muted">{s.short}</span>
            </button>
          </li>
        ))}
      </ol>
      <p className="mt-7 text-lg max-w-[42rem] min-h-[8.5rem] sm:min-h-[7rem]" aria-live="polite">{STAGES[at].text}</p>
      <figcaption className="mt-5 text-sm text-field-muted">The stages of AMLP. Select one to read what it does.</figcaption>
    </figure>
  );
}
