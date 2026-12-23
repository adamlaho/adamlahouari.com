"""Structure handling and simulation for MolCryst Lab. No interface code here."""

from __future__ import annotations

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
    from mace.calculators import MACECalculator

    # "Default" is the head of a fine-tuned model; MACE falls back to the last one.
    return MACECalculator(model_paths=model_path, device=device, default_dtype=dtype, head="Default")


@dataclass
class Result:
    frames: list = field(default_factory=list)
    rows: list = field(default_factory=list)  # step, time_fs, energy_kJmol, temperature_K, fmax
    molecules: int = 0
    intact: bool = True
    stopped_early: bool = False
    seconds: float = 0.0

    def record(self, atoms: Atoms, step: int, time_fs: float):
        e, f = atoms.get_potential_energy(), atoms.get_forces()
        frame = atoms.copy()
        frame.calc = None
        frame.info = {"step": step, "time_fs": time_fs, "energy_eV": float(e)}
        frame.arrays["forces"] = f.copy()
        self.frames.append(frame)
        self.rows.append((
            step, time_fs, e * EV_TO_KJMOL / self.molecules,
            float(atoms.get_temperature()), float(np.linalg.norm(f, axis=1).max()),
        ))


class _OutOfTime(Exception):
    pass


def run(atoms: Atoms, compound: Compound, calc, task: str, *, temperature: float = 300.0, steps: int = 1000,
        timestep: float = 0.5, budget: float = 45.0) -> Result:
    """Run one task and stop cleanly when the time budget is used up."""
    from ase.filters import FrechetCellFilter
    from ase.md.langevin import Langevin
    from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary
    from ase.optimize import BFGS

    atoms = make_whole(atoms)
    result = Result(molecules=count_molecules(atoms, compound))
    before = bonds(atoms)
    atoms.calc = calc
    start = time.monotonic()

    if task == "energy":
        result.record(atoms, 0, 0.0)
    elif task in ("relax", "relax_cell"):
        dyn = BFGS(FrechetCellFilter(atoms) if task == "relax_cell" else atoms, logfile=None)

        def log():
            result.record(atoms, dyn.nsteps, 0.0)
            if time.monotonic() - start > budget:
                raise _OutOfTime

        dyn.attach(log, interval=1)
        try:
            converged = dyn.run(fmax=0.01, steps=steps)
            result.stopped_early = not converged
        except _OutOfTime:
            result.stopped_early = True
    elif task == "nvt":
        MaxwellBoltzmannDistribution(atoms, temperature_K=temperature)
        Stationary(atoms)
        dyn = Langevin(atoms, timestep * units.fs, temperature_K=temperature, friction=0.01 / units.fs)
        every = max(1, steps // 100)

        def log():
            result.record(atoms, dyn.nsteps, dyn.nsteps * timestep)
            if not np.isfinite(result.rows[-1][2]) or result.rows[-1][3] > 5000:
                raise FloatingPointError
            if time.monotonic() - start > budget:
                raise _OutOfTime

        dyn.attach(log, interval=every)
        try:
            dyn.run(steps)
        except _OutOfTime:
            result.stopped_early = True
    else:
        raise ValueError(task)

    result.seconds = time.monotonic() - start
    result.intact = bonds(atoms) == before
    return result
