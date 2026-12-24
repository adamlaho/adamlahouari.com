"""Structure handling and simulation for MolCryst Lab. No interface code here."""

from __future__ import annotations

import json
import os
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# e3nn 0.4.4 and MACE store Python objects in their files. Only files from the
# MolCryst repository are ever loaded; visitors cannot supply a model.
os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")

import numpy as np
from ase import Atoms, units
from ase.geometry import find_mic
from ase.io import read
from ase.neighborlist import natural_cutoffs, neighbor_list

REPO = "adamlaho/MolCryst"
HERE = Path(__file__).parent
STRUCTURES = HERE / "structures"
EV_TO_KJMOL = units.mol / units.kJ
MAX_ATOMS = 600  # in a file
MAX_ATOMS_REPEATED = 1500  # after repeating the cell


@dataclass(frozen=True)
class Compound:
    name: str
    model: str
    formula: dict


COMPOUNDS = {
    c.name: c
    for c in [
        Compound("Acridine", "acridine", {"C": 13, "H": 9, "N": 1}),
        Compound("Benzamide", "bzamid", {"C": 7, "H": 7, "N": 1, "O": 1}),
        Compound("Benzoic acid", "benzac", {"C": 7, "H": 6, "O": 2}),
        Compound("Coumarin", "coumar", {"C": 9, "H": 6, "O": 2}),
        Compound("Durene", "durene", {"C": 10, "H": 14}),
        Compound("Isonicotinamide", "ehowih", {"C": 6, "H": 6, "N": 2, "O": 1}),
        Compound("Niacinamide", "nicoam", {"C": 6, "H": 6, "N": 2, "O": 1}),
        Compound("Nicotinic acid", "nicoac", {"C": 6, "H": 5, "N": 1, "O": 2}),
        Compound("Pyrazinamide", "pyrizin", {"C": 5, "H": 5, "N": 3, "O": 1}),
        Compound("Resorcinol", "resora", {"C": 6, "H": 6, "O": 2}),
    ]
}


class StructureError(ValueError):
    """A problem the visitor can fix; the message is shown as it is."""


def formula_text(formula: dict) -> str:
    return "".join(f"{el}{n if n > 1 else ''}" for el, n in formula.items())


def count_molecules(atoms: Atoms, compound: Compound) -> int:
    """Number of molecules, or an error if the composition is not a multiple of one."""
    have = Counter(atoms.get_chemical_symbols())
    n = have.get("C", 0) // compound.formula["C"]
    if n == 0 or dict(have) != {el: k * n for el, k in compound.formula.items()}:
        raise StructureError(
            f"This model was trained on {compound.name.lower()} only, so the crystal must be made of "
            f"{formula_text(compound.formula)} molecules. The file contains {atoms.get_chemical_formula()}."
        )
    return n


def bonds(atoms: Atoms) -> set[tuple[int, int]]:
    i, j = neighbor_list("ij", atoms, natural_cutoffs(atoms, mult=1.2))
    return {(a, b) for a, b in zip(i.tolist(), j.tolist()) if a < b}


def make_whole(atoms: Atoms) -> Atoms:
    """Join molecules that are cut by the cell boundary, for viewing."""
    out = atoms.copy()
    pos = out.get_positions()
    near: dict[int, list[int]] = {k: [] for k in range(len(out))}
    for a, b in bonds(atoms):
        near[a].append(b)
        near[b].append(a)
    seen: set[int] = set()
    for start in range(len(out)):
        if start in seen:
            continue
        seen.add(start)
        stack, members = [start], [start]
        while stack:
            a = stack.pop()
            for b in near[a]:
                if b not in seen:
                    seen.add(b)
                    step, _ = find_mic(pos[b] - pos[a], out.cell, pbc=True)
                    pos[b] = pos[a] + step
                    stack.append(b)
                    members.append(b)
        frac = np.linalg.solve(out.cell.T, pos[members].mean(axis=0))
        pos[members] -= np.floor(frac + 1e-9) @ out.cell.array
    out.set_positions(pos)
    return out


def check(atoms: Atoms, compound: Compound) -> int:
    if len(atoms) > MAX_ATOMS:
        raise StructureError(f"The structure has {len(atoms)} atoms. The limit here is {MAX_ATOMS}.")
    if atoms.cell.rank < 3 or atoms.get_volume() < 1:
        raise StructureError("The file has no unit cell. These models are for crystals, so a cell is needed.")
    atoms.pbc = True
    n = count_molecules(atoms, compound)
    close = neighbor_list("d", atoms, 0.7)
    if len(close):
        raise StructureError(
            f"Two atoms are only {close.min():.2f} Å apart. The file may contain disorder or duplicate atoms."
        )
    return n


def load_upload(path: str, compound: Compound) -> Atoms:
    if os.path.getsize(path) > 2_000_000:
        raise StructureError("The file is larger than 2 MB. Upload a single structure.")
    try:
        atoms = read(path, index=0)
    except Exception as exc:
        raise StructureError("This file could not be read. Use CIF, extended XYZ or POSCAR.") from exc
    # Keep geometry only: no calculators, constraints or arrays from the file.
    clean = Atoms(numbers=atoms.numbers, positions=atoms.positions, cell=atoms.cell, pbc=True)
    check(clean, compound)
    return clean


def list_structures(compound: str) -> list[str]:
    path = STRUCTURES / f"{COMPOUNDS[compound].model}.xyz"
    return [a.info["label"] for a in read(path, index=":")] if path.exists() else []


def load_structure(compound: str, label: str) -> Atoms:
    path = STRUCTURES / f"{COMPOUNDS[compound].model}.xyz"
    for a in read(path, index=":"):
        if a.info["label"] == label:
            clean = Atoms(numbers=a.numbers, positions=a.positions, cell=a.cell, pbc=True)
            check(clean, COMPOUNDS[compound])
            return clean
    raise StructureError("Choose a starting structure.")


def thickness(atoms: Atoms) -> np.ndarray:
    """Distance between opposite faces of the cell, for each axis."""
    v = atoms.cell.array
    return np.array([
        atoms.get_volume() / np.linalg.norm(np.cross(v[(k + 1) % 3], v[(k + 2) % 3])) for k in range(3)
    ])


def repeat(atoms: Atoms, width: float, limit: int = MAX_ATOMS_REPEATED) -> Atoms:
    """Repeat whole molecules until the cell is `width` thick everywhere, within the atom limit."""
    rep, thick = np.ones(3, dtype=int), thickness(atoms)
    while (thick * rep).min() < width:
        trial = rep.copy()
        trial[int(np.argmin(thick * rep))] += 1
        if len(atoms) * trial.prod() > limit:
            break
        rep = trial
    return make_whole(atoms).repeat(tuple(int(n) for n in rep))


def molecules(atoms: Atoms) -> np.ndarray:
    """Index of the molecule each atom belongs to."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    pairs = np.array(sorted(bonds(atoms))).reshape(-1, 2)
    graph = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(atoms),) * 2)
    return connected_components(graph, directed=False)[1]


CENTRES = "Molecule centres"


def rdf(frames: list[Atoms], largest: float = 10.0) -> dict:
    """Radial distribution functions g(r), averaged over frames with whole molecules.

        g_ab(r) = n_ab(r) / (N_a * rho_b * V_shell(r)),   rho_b = N_b / V

    n_ab(r) is the mean number of b atoms, periodic images included, whose distance
    to an a atom falls in the bin at r (summed over the N_a atoms a), and V_shell(r)
    is the exact volume of that bin. g tends to 1 where there is no order.

    The curves stop at half the thinnest side of the cell. Further out, a crystal
    would be compared with its own periodic copies.
    """
    from matscipy.neighbours import neighbour_list

    first = frames[0]
    end = min(largest, float(thickness(first).min()) / 2)
    symbols = np.array(first.get_chemical_symbols())
    kinds = sorted(set(symbols), key="CNOH".index)
    names = [(a, b) for i, a in enumerate(kinds) for b in kinds[i:]]
    mol = molecules(first)
    mass = first.get_masses()
    total = np.bincount(mol, mass)

    def bins(width):
        edges = np.arange(0.0, end + 1e-9, width)
        return edges, (edges[1:] + edges[:-1]) / 2, 4 / 3 * np.pi * np.diff(edges**3)

    fine, r_fine, shell_fine = bins(0.05)
    coarse, r_coarse, shell_coarse = bins(0.1)
    between = {n: np.zeros(len(r_fine)) for n in names}
    every = {n: np.zeros(len(r_fine)) for n in names}
    centres = np.zeros(len(r_coarse))

    for atoms in frames:
        i, j, d, shift = neighbour_list("ijdS", atoms, end)
        # Molecules are whole, so a pair inside one molecule has no cell shift.
        inside = (mol[i] == mol[j]) & ~shift.any(axis=1)
        for a, b in names:
            pick = (symbols[i] == a) & (symbols[j] == b)
            scale = (symbols == a).sum() * (symbols == b).sum() / atoms.get_volume() * shell_fine * len(frames)
            every[a, b] += np.histogram(d[pick], fine)[0] / scale
            between[a, b] += np.histogram(d[pick & ~inside], fine)[0] / scale
        com = np.array([np.bincount(mol, mass * x) for x in atoms.positions.T]).T / total[:, None]
        points = Atoms("X" * len(com), positions=com, cell=atoms.cell, pbc=True)
        d = neighbour_list("d", points, end)
        centres += np.histogram(d, coarse)[0] / (len(com) ** 2 / atoms.get_volume() * shell_coarse * len(frames))

    curves = {CENTRES: {"r": r_coarse, "between": centres, "all": centres}}
    for a, b in names:
        curves[f"{a}-{b}"] = {"r": r_fine, "between": between[a, b], "all": every[a, b]}
    return {"end": end, "frames": len(frames), "curves": curves}


def calculator(model_path: str, device: str, dtype: str):
    """The original mace-torch calculator: slower, and the reference for TurboMACE."""
    from mace.calculators import MACECalculator

    # "Default" is the head of a fine-tuned model; MACE falls back to the last one.
    return MACECalculator(model_paths=model_path, device=device, default_dtype=dtype, head="Default")


def turbo_calculator(tmace_path: str, device: str, dtype: str, spline_tol: float | None = None):
    """The same trained model run by TurboMACE (arXiv:2612.15932).

    `spline_tol` is the accuracy of its table of radial functions. The default, 1e-7,
    takes about 8 s to prepare on a CPU; 1e-5 takes 2 s and changes forces by about 1e-4 eV/A.
    """
    from turbomace import Program
    from turbomace.ase import TurboMACECalculator

    heads = Program.load(tmace_path).meta.get("heads") or []
    head = ("Default" if "Default" in heads else heads[-1]) if len(heads) > 1 else None
    return TurboMACECalculator(tmace_path, device=device, precision="fp32" if dtype == "float32" else "fp64",
                               head=head, spline_tol=spline_tol)


MAX_FORCE_ERROR = 2e-3  # eV/A; TurboMACE is not used if it differs from mace-torch by more


def force_error(calc, reference: str) -> float:
    """Largest difference from the mace-torch forces saved with the converted model."""
    ref = np.load(reference)
    atoms = Atoms(numbers=ref["numbers"], positions=ref["positions"], cell=ref["cell"], pbc=True)
    atoms.calc = calc
    return float(np.abs(atoms.get_forces() - ref["forces"]).max())


@dataclass
class Result:
    frames: list = field(default_factory=list)
    # step, time_fs, energy_kJmol per molecule, temperature_K, largest force, then the target (a
    # temperature in dynamics, a force in a relaxation), the largest stress and its limit in GPa (cell relaxation)
    rows: list = field(default_factory=list)
    molecules: int = 0
    intact: bool = True
    stopped_early: bool = False  # out of time, or not converged
    stopped_by_user: bool = False
    seconds: float = 0.0
    engine: str = ""


def _snapshot(atoms: Atoms, step: int, time_fs: float, molecules: int, target: float, smax: float = 0.0):
    e, f = atoms.get_potential_energy(), atoms.get_forces()
    frame = Atoms(numbers=atoms.numbers, positions=atoms.positions, cell=atoms.cell, pbc=True)
    frame.info = {"step": step, "time_fs": time_fs, "energy_eV": float(e)}
    frame.arrays["forces"] = f.copy()
    row = (step, time_fs, e * EV_TO_KJMOL / molecules, float(atoms.get_temperature()),
           float(np.linalg.norm(f, axis=1).max()), target,
           float(np.abs(atoms.get_stress()).max() / units.GPa) if smax else 0.0, smax)
    return row, frame


def _read_control(path: str | None) -> dict:
    """What the visitor asked for during the run: a new temperature, or to stop."""
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, TypeError, ValueError):
        return {}


def live(atoms: Atoms, compound: Compound, calc, task: str, *, temperature: float = 300.0, steps: int = 1000,
         timestep: float = 0.5, fmax: float = 0.01, smax: float = 0.1, budget: float = 45.0, control: str | None = None, pace: float = 0.1):
    """Run one task and yield results while it runs.

    Yields lists of new (row, frame) pairs about every `pace` seconds, then one dict
    that says how the run ended. When steps are slow it also yields ("peek", row, frame)
    between two recorded frames, only to be shown. It stops cleanly when the time budget is used up.
    A relaxation has converged when no force is larger than `fmax`, in eV/A.
    With the cell, no part of the stress may be larger than `smax` either, in GPa.
    """
    from ase.filters import FrechetCellFilter
    from ase.md.langevin import Langevin
    from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary
    from ase.optimize import BFGS

    atoms = make_whole(atoms)
    n = count_molecules(atoms, compound)
    before = bonds(atoms)
    atoms.calc = calc
    end = {"stopped_early": False, "stopped_by_user": False}
    dynamics = task == "nvt"
    start = time.monotonic()

    if task == "energy":
        yield [_snapshot(atoms, 0, 0.0, n, 0.0)]
    elif task in ("relax", "relax_cell", "nvt"):
        if dynamics:
            MaxwellBoltzmannDistribution(atoms, temperature_K=temperature)
            Stationary(atoms)
            dyn = Langevin(atoms, timestep * units.fs, temperature_K=temperature, friction=0.01 / units.fs)
            # A frame every 5 fs or so looks smooth; long or large runs keep fewer.
            every = max(round(5 / timestep), -(-steps // min(400, 300_000 // len(atoms))))
        else:
            dyn = BFGS(FrechetCellFilter(atoms) if task == "relax_cell" else atoms, logfile=None)
            every = 1
        # ASE mixes forces and stress in one number for the cell, so the two limits are checked here instead.
        walk = dyn.irun(steps) if dynamics else dyn.irun(fmax=0.0 if task == "relax_cell" else fmax, steps=steps)

        new, sent, seen = [], time.monotonic(), {}
        for done in walk:
            step = dyn.nsteps
            if task == "relax_cell":
                done = bool(np.linalg.norm(atoms.get_forces(), axis=1).max() < fmax
                            and np.abs(atoms.get_stress()).max() / units.GPa < smax)
            if step % every == 0 or done:
                new.append(_snapshot(atoms, step, step * timestep if dynamics else 0.0, n, temperature if dynamics else fmax, smax if task == "relax_cell" else 0.0))
                if not np.isfinite(new[-1][0][2]) or new[-1][0][3] > 5000:
                    raise FloatingPointError
            now = time.monotonic()
            if now - sent > pace:
                if new:
                    yield new
                elif step:
                    yield ("peek", *_snapshot(atoms, step, step * timestep if dynamics else 0.0, n, temperature if dynamics else fmax, smax if task == "relax_cell" else 0.0))
                new, sent = [], time.monotonic()
                asked = _read_control(control)
                if asked.get("stop"):
                    end["stopped_by_user"] = True
                    break
                if dynamics and asked != seen and "temperature" in asked:
                    seen, temperature = asked, float(np.clip(asked["temperature"], 10, 500))
                    dyn.set_temperature(temperature_K=temperature)
            if done:
                break
            if now - start > budget:
                end["stopped_early"] = not done
                break
        else:
            end["stopped_early"] = not done
        if new:
            yield new
    else:
        raise ValueError(task)

    yield {**end, "seconds": time.monotonic() - start, "intact": bonds(atoms) == before}


def collect(result: Result, part) -> bool:
    """Add one item from `live` to a result. True when the run has ended."""
    if isinstance(part, dict):
        for key, value in part.items():
            setattr(result, key, value)
        return True
    if isinstance(part, tuple):  # a peek
        return False
    for row, frame in part:
        result.rows.append(row)
        result.frames.append(frame)
    return False


def run(atoms: Atoms, compound: Compound, calc, task: str, **options) -> Result:
    """Run one task to the end."""
    result = Result(molecules=count_molecules(atoms, compound))
    for part in live(atoms, compound, calc, task, **options):
        collect(result, part)
    return result
