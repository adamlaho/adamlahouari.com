"""Build the starting structures of MolCryst Lab from the MolCryst datasets.

Run it once, on your own machine:

    pip install h5py ase huggingface_hub numpy
    python prepare_structures.py

It downloads the validation sets (about 240 MB in total), groups the frames by
unit cell, keeps the lowest-energy frame of each cell, and writes

    structures/<model>.xyz   one frame per crystal, ready for OVITO
    structures/summary.csv   what was found, with cells and relative energies

A frame is named after a CSD refcode when its cell matches a cell of Table S3 of
the paper. Acridine is not in that table: three forms are named from its own
paper (arXiv:2610.37597) and the rest by their size. Look at the files before you
publish them: delete, rename (the "label" field) or replace frames as you like.
"""

from __future__ import annotations

import argparse
import csv
import json
import re

import h5py
import numpy as np
from ase import Atoms, units
from ase.io import write

from sim import COMPOUNDS, REPO, STRUCTURES, StructureError, check, make_whole

HERE = STRUCTURES.parent
EV_TO_KJMOL = units.mol / units.kJ
# Compounds whose crystals are all listed in Table S3 of the MolCryst paper.
COMPLETE = {name for name in COMPOUNDS if name != "Acridine"}


def differ(p, q) -> tuple[float, float]:
    """Largest relative length difference and largest angle difference (degrees)."""
    p, q = np.asarray(p), np.asarray(q)
    return float(np.max(np.abs(p[:3] / q[:3] - 1))), float(np.max(np.abs(p[3:] - q[3:])))


def references(compound: str) -> list[tuple[str, list[float]]]:
    """Table S3 cells of a compound. Refcodes with the same cell share one name."""
    groups: list[tuple[list[str], list[float]]] = []
    for r in json.loads((HERE / "reference_cells.json").read_text()):
        if r["compound"] != compound:
            continue
        for codes, cell in groups:
            length, angle = differ(r["cell"], cell)
            if length < 0.006 and angle < 1.0:
                codes.append(r["refcode"])
                break
        else:
            groups.append(([r["refcode"]], r["cell"]))
    named = []
    for codes, cell in groups:
        short = [codes[0]] + [re.sub(r"^[A-Z]+", "", c) or c for c in codes[1:]]
        named.append((", ".join(short), cell))
    return named


def frames(path):
    """Yield (atoms, energy in eV) from a MACE HDF5 file, old or new layout."""
    with h5py.File(path, "r") as f:
        for batch in f.values():
            if not isinstance(batch, h5py.Group):
                continue
            for cfg in batch.values():
                node = cfg["properties"]["energy"] if "properties" in cfg else cfg["energy"]
                try:
                    energy = float(np.asarray(node[()]).squeeze())
                except (TypeError, ValueError):
                    continue
                atoms = Atoms(
                    numbers=cfg["atomic_numbers"][()], positions=cfg["positions"][()],
                    cell=np.asarray(cfg["cell"][()]).reshape(3, 3), pbc=True,
                )
                yield atoms, energy


def unique(loose: list[dict], kept: list[dict]) -> list[dict]:
    """Drop stretched copies and doubled cells of crystals that are already kept."""
    out: list[dict] = []
    for e in sorted(loose, key=lambda e: (e["z"], e["e"])):
        for old in [*kept, *out]:
            ratio = e["cell"][:3] / old["cell"][:3]
            angle = np.max(np.abs(e["cell"][3:] - old["cell"][3:]))
            stretched = e["z"] == old["z"] and np.all(np.abs(ratio - 1) < 0.08) and angle < 4 and e["e"] > old["e"]
            times = np.round(ratio)
            doubled = e["z"] > old["z"] and times.prod() == e["z"] / old["z"] and np.all(
                np.abs(ratio / times - 1) < 0.01) and angle < 1
            if stretched or doubled:
                print(f"  left out a {'larger copy' if doubled else 'stretched frame'} of "
                      f"{old.get('label', 'the cell ' + ' x '.join(f'{x:.1f}' for x in old['cell'][:3]))}: "
                      f"{e['z']} molecules, " + " x ".join(f"{x:.1f}" for x in e["cell"][:3]))
                break
        else:
            out.append(e)
    return out


def pick(compound: str, paths) -> list[dict]:
    refs = references(compound)
    best: dict[str, dict] = {}
    loose: list[dict] = []
    skipped = 0
    for path in paths:
        for atoms, energy in frames(path):
            try:
                z = check(atoms, COMPOUNDS[compound])
            except StructureError:
                skipped += 1
                continue
            cell = atoms.cell.cellpar()
            entry = {"atoms": atoms, "z": z, "cell": cell, "e": energy / z}
            near = min(((max(l / 0.02, a / 2.0), name) for name, c in refs for l, a in [differ(cell, c)]), default=None)
            if near and near[0] < 1:
                if near[1] not in best or entry["e"] < best[near[1]]["e"]:
                    best[near[1]] = {**entry, "label": near[1]}
                continue
            for k, old in enumerate(loose):
                length, angle = differ(cell, old["cell"])
                if old["z"] == z and length < 0.04 and angle < 4:
                    if entry["e"] < old["e"]:
                        loose[k] = entry
                    break
            else:
                loose.append(entry)
    if skipped:
        print(f"{compound}: skipped {skipped} frames that failed the checks (composition, cell or overlapping atoms)")
    if compound in COMPLETE:
        # Every crystal has a reference, so other cells are frames caught on the
        # way to one of them: stretched, and far too high in energy to start from.
        loose = []
    loose = unique(loose, list(best.values()))
    for e in loose:
        a, b, c = e["cell"][:3]
        e["label"] = f"{e['z']} molecules, {a:.1f} x {b:.1f} x {c:.1f} Å"
    found = sorted([*best.values(), *loose], key=lambda e: e["e"])
    seen: dict[str, int] = {}
    for e in found:
        seen[e["label"]] = seen.get(e["label"], 0) + 1
        if seen[e["label"]] > 1:
            e["label"] += f" ({seen[e['label']]})"
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*", choices=[c.model for c in COMPOUNDS.values()], help="some compounds only")
    ap.add_argument("--train", action="store_true", help="also read the training sets (about 1 GB more)")
    ap.add_argument("--local", help="folder that already holds the .h5 files")
    args = ap.parse_args()

    STRUCTURES.mkdir(exist_ok=True)
    rows = []
    for name, compound in COMPOUNDS.items():
        if args.only and compound.model not in args.only:
            continue
        files = [f"{compound.model}_valid.h5"] + ([f"{compound.model}_train.h5"] if args.train else [])
        if args.local:
            paths = [f"{args.local}/{f}" for f in files]
        else:
            from huggingface_hub import hf_hub_download

            paths = [hf_hub_download(REPO, f"datasets/{f}") for f in files]
        found = pick(name, paths)
        if not found:
            print(f"{name}: no usable frame found")
            continue
        out = []
        for e in found:
            a = make_whole(e["atoms"])
            rel = (e["e"] - found[0]["e"]) * EV_TO_KJMOL
            a.info = {"label": e["label"], "compound": name, "relative_energy_kJmol": round(rel, 3)}
            out.append(a)
            rows.append([name, e["label"], e["z"], len(a), *np.round(e["cell"], 3), round(a.get_volume(), 2), round(rel, 3)])
        write(STRUCTURES / f"{compound.model}.xyz", out, format="extxyz")
        print(f"{name}: {len(out)} crystals: " + "; ".join(e["label"] for e in found))

    with open(STRUCTURES / "summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["compound", "label", "Z", "atoms", "a", "b", "c", "alpha", "beta", "gamma", "volume_A3",
                    "relative_energy_kJmol"])
        w.writerows(rows)
    print(f"Wrote {STRUCTURES}/summary.csv")


if __name__ == "__main__":
    main()
