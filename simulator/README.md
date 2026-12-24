---
title: MolCryst Lab
colorFrom: purple
colorTo: yellow
sdk: gradio
sdk_version: 6.34.0
python_version: "3.12"
app_file: app.py
pinned: true
license: mit
models:
  - adamlaho/MolCryst
short_description: Run the MolCryst-MLIPs potentials in your browser
---

# MolCryst Lab

Pick a molecular crystal, start from a structure of the training set or upload
your own, and run an energy calculation, a relaxation (with your own force and stress limits) or a short NVT simulation
with cell repetition and radial distribution functions, using the matching fine-tuned MACE potential from
[MolCryst](https://huggingface.co/adamlaho/MolCryst).

Trajectories download as extended XYZ and open directly in OVITO.

Paper: Lahouari et al., *J. Chem. Theory Comput.* 2026, 22, 8783-8796,
[10.1021/acs.jctc.6c00735](https://doi.org/10.1021/acs.jctc.6c00735).

## Files

| File | Role |
| --- | --- |
| `app.py` | The interface |
| `sim.py` | Reading, checking, repeating and simulating structures; radial distribution functions |
| `worker.py` | Converts the models for [TurboMACE](https://github.com/SMTG-Bham/TurboMACE), checks them against mace-torch, and runs on the CPU |
| `viewer.html` | The 3D view, with no outside library |
| `prepare_structures.py` | Run once: builds `structures/` from the MolCryst datasets |
| `structures/*.xyz` | Starting structures, one file per compound |
| `reference_cells.json` | Known cells: Table S3 of the paper, and three forms of acridine |
