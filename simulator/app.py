"""MolCryst Lab: run the MolCryst-MLIPs potentials from a browser."""

from __future__ import annotations



def seconds(model_path, atoms, name, task, *_):
    """GPU time to reserve. Visitors have a daily allowance, so ask for little."""
    return 20 if task == "energy" else 60


try:
    import spaces  # ZeroGPU; must be imported before torch

    gpu = spaces.GPU(duration=seconds)
except ImportError:
    def gpu(fn):
        return fn

import csv
import html
import json
import os
import tempfile
from pathlib import Path

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

import gradio as gr
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from ase.io import write

import sim

TASKS = {
    "Molecular dynamics (NVT)": "nvt",
    "Relax atoms": "relax",
    "Relax atoms and cell": "relax_cell",
    "Energy and forces": "energy",
}
UPLOAD = "Upload my own"
SIZES = {"No repeat": 0.0, "9 Å": 9.0, "14 Å": 14.0, "20 Å": 20.0}
VIEWER = (sim.HERE / "viewer.html").read_text(encoding="utf-8")
INTRO = (
    "Press Run to simulate it. A run may use up to 45 seconds of GPU time. "
    "If you see a ZeroGPU limit message, sign in to Hugging Face for more time."
)
VIOLET, PINK = "#57068c", "#c2255c"

plt.rcParams.update({
    "font.size": 22, "axes.titlesize": 22, "axes.labelsize": 22, "xtick.labelsize": 22,
    "ytick.labelsize": 22, "legend.fontsize": 22, "axes.spines.top": False, "axes.spines.right": False,
})


def viewer(frames, note: str, labels: list[str]) -> str:
    """3D view in a locked frame. It loads nothing from other sites and is built from numbers only."""
    # Large cells get fewer frames, to keep the page light. The download has them all.
    every = max(1, -(-len(frames) // min(100, max(20, 60_000 // len(frames[0])))))
    keep, first = frames[::every], frames[0]
    data = {
        "title": note,
        "symbols": first.get_chemical_symbols(),
        "cell": np.round(keep[-1].cell.array, 3).tolist(),
        # Molecules are whole, so a bond longer than 2.2 A here is one through the cell wall.
        "bonds": [p for p in sorted(sim.bonds(first)) if np.linalg.norm(first.positions[p[0]] - first.positions[p[1]]) < 2.2],
        "frames": [np.round(a.positions, 2).ravel().tolist() for a in keep],
        "labels": labels[::every],
    }
    # "</" must not appear inside a script element.
    page = VIEWER.replace("/*DATA*/null", json.dumps(data).replace("</", "<\\/"))
    return (
        f'<iframe title="{html.escape(note, quote=True)}" sandbox="allow-scripts" '
        f'style="width:100%;height:460px;border:0;border-radius:6px" srcdoc="{html.escape(page, quote=True)}"></iframe>'
    )


def starting_atoms(name, choice, upload, size, task):
    if choice and choice != UPLOAD:
        atoms = sim.load_structure(name, choice)
    elif upload:
        atoms = sim.load_upload(upload, sim.COMPOUNDS[name])
    else:
        raise sim.StructureError("Choose a starting structure, or upload a CIF, XYZ or POSCAR file.")
    # Only dynamics need a large cell; other results do not depend on it.
    return sim.repeat(atoms, SIZES[size] if task == "nvt" else 0)


def preview(name, choice, upload, size, task_label):
    """Show the crystal, with its repeated cell, before anything is run."""
    if (not choice or choice == UPLOAD) and not upload:
        return "", INTRO
    dynamics = TASKS[task_label] == "nvt"
    try:
        atoms = starting_atoms(name, choice, upload, size, TASKS[task_label])
    except sim.StructureError as exc:
        raise gr.Error(str(exc), print_exception=False) from exc
    thick = sim.thickness(atoms).min()
    note = f"**{sim.count_molecules(atoms, sim.COMPOUNDS[name])} molecules, {len(atoms)} atoms.** "
    if dynamics:
        note += f"The cell is {thick:.1f} Å at its thinnest, so the RDF will reach {min(10, thick / 2):.1f} Å."
    if dynamics and thick < SIZES[size]:
        note += f" The size is limited to {sim.MAX_ATOMS_REPEATED} atoms."
    return viewer([atoms], f"{name}, starting structure", [""]), f"{note}\n\n{INTRO}"


def rdf_plot(data, pair, inside):
    if not data:
        return gr.update(visible=False)
    curve = data["curves"].get(pair) or data["curves"][sim.CENTRES]
    fig, ax = plt.subplots(figsize=(9, 7), layout="constrained")
    ax.plot(curve["r"], curve["all" if inside else "between"], color=VIOLET, lw=2.5)
    ax.axhline(1, color="0.4", ls="--", lw=1.5)
    ax.set(xlabel="Distance r (Å)", ylabel="g(r)", title=pair, xlim=(0, data["end"]))
    ax.set_ylim(bottom=0)
    ax.set_box_aspect(1)
    plt.close(fig)
    return gr.update(value=fig, visible=True)


def plots(result: sim.Result, task: str, temperature: float):
    if task == "energy":
        return None
    rows = np.array(result.rows)
    x, label = (rows[:, 1] / 1000, "Time (ps)") if task == "nvt" else (rows[:, 0], "Step")
    fig, axes = plt.subplots(1, 2, figsize=(15, 7), layout="constrained")
    axes[0].plot(x, rows[:, 2] - rows[0, 2], color=VIOLET, lw=2.5)
    axes[0].set(xlabel=label, ylabel="Energy change\n(kJ/mol per molecule)")
    if task == "nvt":
        axes[1].plot(x, rows[:, 3], color=PINK, lw=2.5)
        axes[1].axhline(temperature, color="0.4", ls="--", lw=1.5)
        axes[1].set(xlabel=label, ylabel="Temperature (K)")
    else:
        axes[1].semilogy(x, rows[:, 4], color=PINK, lw=2.5)
        axes[1].axhline(0.01, color="0.4", ls="--", lw=1.5)
        axes[1].set(xlabel=label, ylabel="Largest force (eV/Å)")
    for ax in axes:
        ax.set_box_aspect(1)
        ax.locator_params(axis="x", nbins=4)
    return fig


def summary(result: sim.Result, task: str, steps: int, timestep: float, start_cell) -> str:
    first, last = result.rows[0], result.rows[-1]
    n = len(result.frames[0])
    lines = [f"**{result.molecules} molecules, {n} atoms**, finished in {result.seconds:.0f} s."]
    if task == "energy":
        lines.append(f"Energy: {last[2]:.2f} kJ/mol per molecule, on the energy scale of the model. "
                     f"Largest force: {last[4]:.3f} eV/Å.")
    elif task == "nvt":
        half = np.array(result.rows)[len(result.rows) // 2:]
        lines.append(f"{last[1] / 1000:.2f} ps in steps of {timestep} fs. "
                     f"Mean temperature in the second half: {half[:, 3].mean():.0f} K.")
        if result.stopped_early:
            lines.append(f"The time limit was reached after {last[0]} of {steps} steps. Use fewer molecules or fewer steps.")
    else:
        lines.append(f"The energy went down by {first[2] - last[2]:.2f} kJ/mol per molecule in {last[0]} steps. "
                     f"Largest force now: {last[4]:.3f} eV/Å.")
        if result.stopped_early:
            lines.append("It is not fully relaxed: the target is 0.01 eV/Å.")
        if task == "relax_cell":
            end = result.frames[-1].cell
            lines.append(f"Volume change: {100 * (end.volume / start_cell.volume - 1):+.1f}%. New cell: "
                         + ", ".join(f"{v:.2f}" for v in end.lengths()) + " Å; "
                         + ", ".join(f"{v:.1f}" for v in end.angles()) + "°.")
    if task != "energy":
        lines.append("All molecules kept their bonds." if result.intact else
                     "**Some bonds changed.** These models are not made for reactions, so do not trust this run.")
    return "\n\n".join(lines)


@gpu
def compute(model_path, atoms, name, task, temperature, steps, timestep):
    """The only part that needs a GPU."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # Dynamics in single precision for speed; energies and relaxations in double.
    calc = sim.calculator(model_path, device, "float32" if task == "nvt" else "float64")
    return sim.run(atoms, sim.COMPOUNDS[name], calc, task, temperature=temperature, steps=steps, timestep=timestep)


def model_file(name: str) -> str:
    from huggingface_hub import hf_hub_download

    return hf_hub_download(sim.REPO, f"models/{sim.COMPOUNDS[name].model}.model")


def simulate(name, choice, upload, task_label, temperature, steps, timestep, size, pair, inside):
    try:
        compound = sim.COMPOUNDS[name]
        task = TASKS[task_label]
        atoms = starting_atoms(name, choice, upload, size, task)
        # The sliders set these limits too; the API must respect them as well.
        temperature = float(np.clip(temperature, 10, 500))
        steps = int(np.clip(steps, 10, 5000)) if task == "nvt" else 300
        timestep = float(np.clip(timestep, 0.25, 1.0))
        cell = atoms.cell.copy()
        result = compute(model_file(name), atoms, name, task, temperature, steps, timestep)
    except sim.StructureError as exc:
        raise gr.Error(str(exc), print_exception=False) from exc
    except FloatingPointError as exc:
        raise gr.Error("The simulation became unstable. Relax the structure first, or lower the temperature.",
                       print_exception=False) from exc

    folder = Path(tempfile.mkdtemp())
    stem = f"{compound.model}_{task}"
    write(folder / f"{stem}.xyz", result.frames, format="extxyz")
    with open(folder / f"{stem}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "time_fs", "energy_kJmol_per_molecule", "temperature_K", "max_force_eV_A"])
        w.writerows(result.rows)
    files = [str(folder / f"{stem}.xyz"), str(folder / f"{stem}.csv")]
    if task in ("relax", "relax_cell"):
        last = result.frames[-1].copy()
        last.arrays.pop("forces", None)
        write(folder / f"{stem}_final.cif", last)
        files.append(str(folder / f"{stem}_final.cif"))
    fig = plots(result, task, temperature)
    data = None
    if task == "nvt":
        # The first half of the run is left out: the crystal is still warming up.
        data = sim.rdf(result.frames[len(result.frames) // 2:])
        for kind in ("between", "all"):
            path = folder / f"{stem}_rdf_{'between_molecules' if kind == 'between' else 'all_atoms'}.csv"
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["pair", "r_A", "g"])
                for label, c in data["curves"].items():
                    w.writerows([label, f"{x:.3f}", f"{g:.5f}"] for x, g in zip(c["r"], c[kind]))
            files.append(str(path))
    choices = list(data["curves"]) if data else [sim.CENTRES]
    pair = pair if pair in choices else sim.CENTRES
    ticks = [f"{row[1] / 1000:.2f} ps" if task == "nvt" else f"step {row[0]}" for row in result.rows]
    out = (viewer(result.frames, f"{name}, {task_label.lower()}", ticks), summary(result, task, steps, timestep, cell),
           gr.update(value=fig, visible=fig is not None), gr.update(value=files, visible=True),
           data, gr.update(visible=data is not None), gr.update(choices=choices, value=pair), rdf_plot(data, pair, inside))
    if fig is not None:
        plt.close(fig)
    return out


def structure_choices(name):
    labels = sim.list_structures(name)
    return gr.update(choices=[*labels, UPLOAD], value=labels[0] if labels else UPLOAD), gr.update(visible=not labels)


THEME = gr.themes.Base(
    primary_hue=gr.themes.Color(*["#f6f3fa", "#eee6f5", "#dcc8ec", "#c39fde", "#a56bcb", "#8a3db8", "#57068c", "#4b0579", "#3f0467", "#2f034d", "#1d0b33"]),
    neutral_hue="zinc", font=[gr.themes.GoogleFont("Archivo"), "sans-serif"], radius_size="sm",
)

with gr.Blocks(title="MolCryst Lab") as demo:
    with gr.Row():
        with gr.Column(scale=2, min_width=300):
            name = gr.Dropdown(list(sim.COMPOUNDS), value="Resorcinol", label="Compound")
            labels = sim.list_structures("Resorcinol")
            choice = gr.Dropdown([*labels, UPLOAD], value=labels[0] if labels else UPLOAD, label="Starting structure",
                                 info="Lowest-energy training frame of each crystal, or your own file")
            upload = gr.File(label="CIF, extended XYZ or POSCAR", type="filepath", visible=not labels, height=150)
            task = gr.Radio(list(TASKS), value="Molecular dynamics (NVT)", label="Calculation")
            with gr.Group() as md:
                temperature = gr.Slider(25, 500, value=300, step=5, label="Temperature (K)")
                steps = gr.Slider(100, 3000, value=500, step=100, label="Steps")
                timestep = gr.Slider(0.25, 1.0, value=0.5, step=0.25, label="Time step (fs)")
            size = gr.Radio(list(SIZES), value="14 Å", label="Repeat the cell until it is this thick",
                            info="The RDF is valid up to half of this. Larger cells run more slowly.")
            go = gr.Button("Run", variant="primary")
        with gr.Column(scale=4, min_width=320):
            view = gr.HTML()
            text = gr.Markdown(INTRO)
            plot = gr.Plot(show_label=False, visible=False)
            rdf_state = gr.State()
            with gr.Group(visible=False) as rdf_box:
                pair = gr.Dropdown([sim.CENTRES], value=sim.CENTRES, label="Radial distribution function",
                                   info="Average over the second half of the run")
                inside = gr.Checkbox(value=False, label="Include pairs inside the same molecule")
                rdf_fig = gr.Plot(show_label=False)
            files = gr.File(label="Trajectory (opens in OVITO) and log", file_count="multiple", visible=False)
    with gr.Accordion("What these models can and cannot do", open=False):
        gr.Markdown(
            "Each model knows one compound, near the crystals it was trained on. It does not describe reactions, "
            "mixtures or isolated molecules, and short runs are for exploring, not for publication.\n\n"
            "The acridine model was trained without stress data, so take its cell relaxations with care.\n\n"
            "Energies are potential energies. They do not include the thermal and entropy effects that decide "
            "which polymorph is stable at a given temperature.\n\n"
            "Please cite [MolCryst-MLIPs](https://doi.org/10.1021/acs.jctc.6c00735); for acridine, "
            "[arXiv:2610.37597](https://arxiv.org/abs/2610.37597)."
        )

    name.change(structure_choices, name, [choice, upload], show_progress="hidden")
    choice.change(lambda c: gr.update(visible=c == UPLOAD), choice, upload, show_progress="hidden")
    task.change(lambda t: [gr.update(visible=TASKS[t] == "nvt")] * 2, task, [md, size], show_progress="hidden")
    for event in (demo.load, choice.change, upload.change, size.change, task.change):
        event(preview, [name, choice, upload, size, task], [view, text], show_progress="hidden")
    for control in (pair, inside):
        control.input(rdf_plot, [rdf_state, pair, inside], rdf_fig, show_progress="hidden")
    go.click(simulate, [name, choice, upload, task, temperature, steps, timestep, size, pair, inside],
             [view, text, plot, files, rdf_state, rdf_box, pair, rdf_fig],
             concurrency_limit=1)

if __name__ == "__main__":
    # Server-side rendering, on by default in Spaces, leaves this page blank there.
    demo.queue(max_size=20).launch(theme=THEME, ssr_mode=False)
