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


def plain_model(path: str):
    """A published model as an ordinary MACE model.

    The files of the MolCryst repository are compiled (TorchScript), which TurboMACE
    cannot read. They are fine-tuned from MACE-MH-1, so the model is built again with
    the settings of MH-1 and filled with the weights of the file. `export` then checks
    that it gives the same forces as the file.
    """
    import torch
    from e3nn import o3
    from mace import modules

    old = torch.load(path, map_location="cpu", weights_only=False)
    if not isinstance(old, torch.jit.ScriptModule):
        return old
    weights = old.state_dict()
    heads = list(getattr(old, "heads", ["Default"]))
    neighbours = [getattr(getattr(old.interactions, str(i)), "avg_num_neighbors", None) for i in range(2)]
    block = modules.interaction_classes["RealAgnosticResidualNonLinearInteractionBlock"]
    count = len(weights["atomic_numbers"])
    dtype = weights["scale_shift.scale"].dtype
    torch.set_default_dtype(dtype)
    new = modules.ScaleShiftMACE(
        r_max=float(weights["r_max"]), num_bessel=len(weights["radial_embedding.bessel_fn.bessel_weights"]),
        num_polynomial_cutoff=int(weights["radial_embedding.cutoff_fn.p"]), max_ell=3,
        interaction_cls=block, interaction_cls_first=block, num_interactions=2, num_elements=count,
        hidden_irreps=o3.Irreps("512x0e+512x1o"), edge_irreps=o3.Irreps("128x0e+128x1o"), MLP_irreps=o3.Irreps("16x0e"),
        gate=torch.nn.functional.silu, use_reduced_cg=False, use_so3=False, use_agnostic_product=True, use_edge_irreps_first=True,
        use_last_readout_only=False, use_embedding_readout=False, readout_cls=modules.blocks.NonLinearReadoutBlock,
        avg_num_neighbors=float(neighbours[0]) if neighbours[0] is not None else 1.0,
        atomic_numbers=weights["atomic_numbers"].tolist(), correlation=3, radial_type="bessel", apply_cutoff=False,
        radial_MLP=[64, 64, 64], pair_repulsion=True, distance_transform="Agnesi", heads=heads,
        atomic_energies=weights["atomic_energies_fn.atomic_energies"].numpy(),
        atomic_inter_scale=weights["scale_shift.scale"].numpy(), atomic_inter_shift=weights["scale_shift.shift"].numpy(),
    )
    missing, extra = new.load_state_dict(weights, strict=False)
    # Written differently by MACE versions, but without any trained number.
    missing = [k for k in missing if not k.endswith("avg_num_neighbors")]
    extra = [k for k in extra if ".equivariant_nonlin." not in k and not k.endswith("avg_num_neighbors")]
    if missing or extra:
        raise ValueError(f"this is not a MACE-MH-1 model: missing {missing[:3]}, unknown {extra[:3]}")
    return new.eval()


def export(model: str, structure: str, out: str) -> None:
    from ase.io import read
    from turbomace.export import export_model

    export_model(plain_model(model)).save(out + ".part")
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
