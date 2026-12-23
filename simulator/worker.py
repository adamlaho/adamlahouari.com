"""Work done outside the app process: converting models for TurboMACE, and runs on the CPU.

A separate process is needed because ZeroGPU copies the app process for each GPU run,
and a copy made after CPU threads have started can hang.

    python worker.py export MODEL STRUCTURE.xyz OUT.tmace   convert, and compare with mace-torch
    python worker.py run                                    job on stdin, results on stdout (pickle)
"""

from __future__ import annotations

import os
import pickle
import sys

import numpy as np

import sim


def export(model: str, structure: str, out: str) -> None:
    from ase.io import read
    from turbomace.export import export_model_file

    export_model_file(model).save(out + ".part")
    atoms = read(structure)
    # Leave the symmetric positions, where many forces cancel and errors would hide.
    atoms.rattle(0.02, seed=0)
    atoms.calc = sim.calculator(model, "cpu", "float64")
    np.savez(out + ".npz", numbers=atoms.numbers, positions=atoms.positions, cell=atoms.cell.array,
             forces=atoms.get_forces())
    error = sim.force_error(sim.turbo_calculator(out + ".part", "cpu", "float64"), out + ".npz")
    print(f"{os.path.basename(model)}: largest force difference from mace-torch {error:.1e} eV/A", flush=True)
    if not error < sim.MAX_FORCE_ERROR:
        raise SystemExit("TurboMACE does not reproduce this model")
    os.replace(out + ".part", out)


def run() -> None:
    out, sys.stdout = sys.stdout.buffer, sys.stderr
    (model, tmace), atoms, name, task, options = pickle.load(sys.stdin.buffer)
    dtype = "float32" if task == "nvt" else "float64"

    def send(part):
        pickle.dump(part, out)
        out.flush()

    try:
        if tmace:
            calc, engine = sim.turbo_calculator(tmace, "cpu", dtype, spline_tol=1e-5 if task == "nvt" else None), "TurboMACE"
        else:
            calc, engine = sim.calculator(model, "cpu", dtype), "mace-torch"
        send(engine)
        for part in sim.live(atoms, sim.COMPOUNDS[name], calc, task, **options):
            send(part)
    except Exception as exc:
        send(exc if isinstance(exc, (FloatingPointError, sim.StructureError)) else RuntimeError(repr(exc)))


if __name__ == "__main__":
    export(*sys.argv[2:]) if sys.argv[1] == "export" else run()
