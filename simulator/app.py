"""MolCryst Lab: run the MolCryst-MLIPs potentials from a browser."""

from __future__ import annotations



def seconds(files, atoms, name, task, *_):
    """GPU time to reserve. Visitors have a daily allowance, so ask for little."""
    return 20 if task == "energy" else 60


try:
    import spaces  # ZeroGPU; must be imported before torch
    from spaces.zero.errors import ZeroGPUClientError, ZeroGPUTaskAborted, ZeroGPUTaskException

    gpu = spaces.GPU(duration=seconds)
except ImportError:
    class ZeroGPUClientError(Exception):
        """Stands in for the ZeroGPU errors when the app runs elsewhere."""

    class ZeroGPUTaskAborted(ZeroGPUClientError):
        pass

    class ZeroGPUTaskException(ZeroGPUClientError):
        pass

    def gpu(fn):
        return fn

import csv
import html
import json
import os
import pickle
import subprocess
import sys
import tempfile
import threading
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
    "Press Run and watch it move as it is computed. A run lasts up to 45 seconds. "
    "Sign in to Hugging Face for more GPU time; without any left, a smaller crystal runs on the CPU."
)
WORK = Path(tempfile.gettempdir()) / "molcryst-lab"
WORK.mkdir(exist_ok=True)
SECONDS_GPU, SECONDS_CPU = 45.0, 60.0
CPU_CELL = "9 Å"  # cell thickness used on the CPU
VIOLET, PINK = "#57068c", "#c2255c"

plt.rcParams.update({
    "font.size": 22, "axes.titlesize": 22, "axes.labelsize": 22, "xtick.labelsize": 22,
    "ytick.labelsize": 22, "legend.fontsize": 22, "axes.spines.top": False, "axes.spines.right": False,
})


def scene(pairs, note: str, mode: str, dynamics: bool) -> dict:
    """What the 3D view needs to draw some (row, frame) pairs. Numbers only."""
    first = pairs[0][1]
    start = first.info.get("first_energy", 0.0)
    return {
        "mode": mode, "title": note, "dynamics": dynamics,
        "symbols": first.get_chemical_symbols(),
        # Molecules are whole, so a bond longer than 2.2 A here is one through the cell wall.
        "bonds": first.info["bonds"],
        "frames": [np.round(f.positions, 2).ravel().tolist() for _, f in pairs],
        "cells": [np.round(f.cell.array, 3).tolist() for _, f in (pairs if not dynamics else pairs[-1:])],
        # step, time (ps), energy change, temperature, largest force, target temperature
        "rows": [[r[0], round(r[1] / 1000, 4), round(r[2] - start, 3), round(r[3], 1), round(r[4], 4), r[5]] for r, _ in pairs],
    }


def visible_bonds(atoms) -> list:
    return [p for p in sorted(sim.bonds(atoms)) if np.linalg.norm(atoms.positions[p[0]] - atoms.positions[p[1]]) < 2.2]


def thin(pairs) -> list:
    """Large cells get fewer frames, to keep the page light. The download has them all."""
    every = max(1, -(-len(pairs) // min(400, max(40, 120_000 // len(pairs[0][1])))))
    return pairs[::every]


def viewer(data: dict) -> str:
    """3D view in a locked frame that loads nothing from other sites. Later scenes reach it as messages."""
    # "</" must not appear inside a script element.
    page = VIEWER.replace("/*DATA*/null", json.dumps(data).replace("</", "<\\/"))
    return (
        f'<iframe title="Crystal view" id="crystal" sandbox="allow-scripts" '
        f'style="width:100%;height:600px;border:0;border-radius:6px" srcdoc="{html.escape(page, quote=True)}"></iframe>'
    )


# Hands each new scene to the 3D view, without rebuilding it.
SEND = """(scene) => {
  const view = document.getElementById('crystal');
  if (view && scene) view.contentWindow.postMessage(scene, '*');
}"""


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
    atoms.info = {"bonds": visible_bonds(atoms)}
    data = scene([((0, 0.0, 0.0, 0.0, 0.0, 0.0), atoms)], f"{name}, starting structure", "still", dynamics)
    return viewer(data), f"{note}\n\n{INTRO}"


def rdf_plot(data, pair, inside):
    if not data:
        return gr.update(value=None, visible=False)
    curve = data["curves"].get(pair) or data["curves"][sim.CENTRES]
    fig, ax = plt.subplots(figsize=(9, 7), layout="constrained")
    ax.plot(curve["r"], curve["all" if inside else "between"], color=VIOLET, lw=2.5)
    ax.axhline(1, color="0.4", ls="--", lw=1.5)
    ax.set(xlabel="Distance r (Å)", ylabel="g(r)", title=pair, xlim=(0, data["end"]))
    ax.set_ylim(bottom=0)
    ax.set_box_aspect(1)
    plt.close(fig)
    return gr.update(value=fig, visible=True)


def plots(result: sim.Result, task: str):
    if task == "energy":
        return None
    rows = np.array(result.rows)
    x, label = (rows[:, 1] / 1000, "Time (ps)") if task == "nvt" else (rows[:, 0], "Step")
    fig, axes = plt.subplots(1, 2, figsize=(15, 7), layout="constrained")
    axes[0].plot(x, rows[:, 2] - rows[0, 2], color=VIOLET, lw=2.5)
    axes[0].set(xlabel=label, ylabel="Energy change\n(kJ/mol per molecule)")
    if task == "nvt":
        axes[1].plot(x, rows[:, 3], color=PINK, lw=2.5)
        axes[1].plot(x, rows[:, 5], color="0.4", ls="--", lw=1.5)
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
    lines = [f"**{result.molecules} molecules, {n} atoms**, finished in {result.seconds:.0f} s with {result.engine}."]
    if task == "energy":
        lines.append(f"Energy: {last[2]:.2f} kJ/mol per molecule, on the energy scale of the model. "
                     f"Largest force: {last[4]:.3f} eV/Å.")
    elif task == "nvt":
        half = np.array(result.rows)[len(result.rows) // 2:]
        lines.append(f"{last[1] / 1000:.2f} ps in steps of {timestep} fs. "
                     f"Mean temperature in the second half: {half[:, 3].mean():.0f} K. "
                     f"Speed: {last[0] / max(result.seconds, 0.1):.0f} steps per second.")
        if len(set(half[:, 5])) > 1:
            lines.append("The target temperature changed in the second half, so the RDF mixes temperatures.")
        if result.stopped_by_user:
            lines.append(f"Stopped after {last[0]} of {steps} steps.")
        elif result.stopped_early:
            lines.append(f"The time limit was reached after {last[0]} of {steps} steps. A smaller cell goes further.")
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


LOADED: dict = {}  # calculators kept by a GPU process between runs


def gpu_calculator(files, dtype):
    """TurboMACE if it reproduces mace-torch on this GPU, otherwise mace-torch itself."""
    if (files, dtype) not in LOADED:
        model, tmace = files
        device = "cuda" if torch.cuda.is_available() else "cpu"
        LOADED.clear()
        if tmace:
            try:
                calc = sim.turbo_calculator(tmace, device, dtype)
                error = sim.force_error(calc, tmace + ".npz")
                print(f"TurboMACE on {device}, {dtype}: largest force difference {error:.1e} eV/A", flush=True)
                if error < sim.MAX_FORCE_ERROR:
                    LOADED[files, dtype] = (sim.turbo_calculator(tmace, device, dtype), "TurboMACE")
            except Exception as exc:
                print(f"TurboMACE failed on {device}: {exc!r}", flush=True)
        if not LOADED:
            LOADED[files, dtype] = (sim.calculator(model, device, dtype), "mace-torch")
    return LOADED[files, dtype]


@gpu
def compute(files, atoms, name, task, options):
    """The only part that needs a GPU. Yields results while it runs."""
    # Dynamics in single precision for speed; energies and relaxations in double.
    calc, engine = gpu_calculator(files, "float32" if task == "nvt" else "float64")
    yield f"{engine} on a GPU"
    yield from sim.live(atoms, sim.COMPOUNDS[name], calc, task, budget=SECONDS_GPU, **options)


def compute_cpu(tmace, atoms, name, task, options):
    """The same run on the processor, in its own process."""
    with subprocess.Popen([sys.executable, str(sim.HERE / "worker.py"), "run"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as job:
        try:
            pickle.dump((tmace, atoms, name, task, {**options, "budget": SECONDS_CPU}), job.stdin)
            job.stdin.close()
            yield "TurboMACE on the CPU"
            while True:
                part = pickle.load(job.stdout)
                if isinstance(part, Exception):
                    raise part
                yield part
                if isinstance(part, dict):
                    return
        except EOFError as exc:
            raise RuntimeError("The CPU run ended without a result.") from exc
        finally:
            job.kill()


def model_file(name: str) -> str:
    from huggingface_hub import hf_hub_download

    return hf_hub_download(sim.REPO, f"models/{sim.COMPOUNDS[name].model}.model")


CONVERTING = {name: threading.Lock() for name in sim.COMPOUNDS}
CONVERTED: dict = {}


def turbo_file(name: str, atoms) -> str | None:
    """The model converted for TurboMACE and checked, or None if that did not work. Done once per model."""
    with CONVERTING[name]:
        if name not in CONVERTED:
            stem = sim.COMPOUNDS[name].model
            structure, out = WORK / f"{stem}_check.xyz", WORK / f"{stem}.tmace"
            write(structure, atoms, format="extxyz")
            job = subprocess.run([sys.executable, str(sim.HERE / "worker.py"), "export", model_file(name), str(structure), str(out)])
            CONVERTED[name] = str(out) if job.returncode == 0 else None
        return CONVERTED[name]


def convert_all():
    """Prepare every model in the background, so that visitors do not wait for it."""
    for name in ["Resorcinol", *sim.COMPOUNDS]:
        labels = sim.list_structures(name)
        try:
            if labels:
                turbo_file(name, sim.load_structure(name, labels[0]))
        except Exception as exc:
            print(f"Could not prepare {name}: {exc!r}", flush=True)


def control_file(request: gr.Request | None) -> str:
    key = "".join(c for c in str(getattr(request, "session_hash", "") or "local") if c.isalnum())
    return str(WORK / f"control_{key}.json")


def ask(request, **what):
    """Leave a note for the running simulation, which reads it several times per second."""
    path = control_file(request)
    with open(path + ".part", "w") as f:
        json.dump(what, f)
    os.replace(path + ".part", path)


def change_temperature(value, request: gr.Request):
    ask(request, temperature=float(value))


def stop(request: gr.Request):
    ask(request, stop=True)


def stream(name, atoms, task, options, make_cpu_atoms):
    """Run on a GPU, or on the CPU when the visitor has no GPU time left. Yields (atoms, part)."""
    checked = next((sim.load_structure(name, x) for x in sim.list_structures(name)[:1]), None)
    tmace = turbo_file(name, checked if checked is not None else make_cpu_atoms("No repeat"))
    use = tmace if CONVERTED.get("gpu", True) else None
    started = False
    try:
        try:
            for part in compute((model_file(name), use), atoms, name, task, options):
                started = started or isinstance(part, list)
                yield atoms, part
            return
        except ZeroGPUTaskAborted:
            if started or not use:
                raise
            # The GPU process died before the first result: do without TurboMACE there from now on.
            print("GPU process aborted; using mace-torch on the GPU from now on", flush=True)
            CONVERTED["gpu"] = False
            for part in compute((model_file(name), None), atoms, name, task, options):
                yield atoms, part
            return
    except ZeroGPUTaskException as exc:
        raise getattr(exc, "exception", exc) from exc
    except ZeroGPUTaskAborted as exc:
        raise gr.Error("The GPU stopped during the run. Please try again.", print_exception=False) from exc
    except ZeroGPUClientError as exc:
        if not tmace:
            raise
        print(f"No GPU for this visitor ({exc}); running on the CPU", flush=True)
    small = make_cpu_atoms(CPU_CELL)
    for part in compute_cpu(tmace, small, name, task, options):
        yield small, part


def simulate(name, choice, upload, task_label, temperature, steps, timestep, size, pair, inside, request: gr.Request):
    keep = gr.update()
    controls = lambda running: (gr.update(interactive=not running), gr.update(visible=running))
    try:
        compound = sim.COMPOUNDS[name]
        task = TASKS[task_label]
        dynamics = task == "nvt"
        atoms = starting_atoms(name, choice, upload, size, task)
        # The sliders set these limits too; the API must respect them as well.
        temperature = float(np.clip(temperature, 10, 500))
        steps = int(np.clip(steps, 10, 20000)) if dynamics else 300
        timestep = float(np.clip(timestep, 0.25, 1.0))
        control = control_file(request)
        Path(control).unlink(missing_ok=True)
        options = {"temperature": temperature, "steps": steps, "timestep": timestep, "control": control}
        # The same starting structure with a thinner cell, for the CPU.
        smaller = lambda width: starting_atoms(name, choice, upload, min(size, width, key=SIZES.get), task)
        title = f"{name}, {task_label.lower()}"

        yield (keep, "Getting a GPU and loading the model. The first run of each compound takes longer.",
               gr.update(visible=False), gr.update(visible=False), None, gr.update(visible=False), keep, gr.update(visible=False), *controls(True))
        result, links, start_energy = None, None, 0.0
        for atoms, part in stream(name, atoms, task, options, smaller):
            if isinstance(part, str):
                cell = atoms.cell.copy()
                result = sim.Result(molecules=sim.count_molecules(atoms, compound), engine=part)
                text = f"**{result.molecules} molecules, {len(atoms)} atoms.** Running with {part}."
                if part.endswith("CPU"):
                    text += (" You have no free GPU time left, so this is a smaller crystal, at a lower speed. "
                             "Sign in to Hugging Face for more GPU time.")
                if dynamics:
                    text += "\n\nMove the temperature slider to heat or cool the crystal while it runs."
                yield keep, text, keep, keep, keep, keep, keep, keep, *controls(True)
                continue
            if sim.collect(result, part):
                break
            if links is None:
                links, start_energy = visible_bonds(result.frames[0]), result.rows[0][2]
            for _, frame in part:
                frame.info.update(bonds=links, first_energy=start_energy)
            # Send only the last few new frames; the full trajectory follows at the end.
            yield scene(part[-4:], title, "live", dynamics), keep, keep, keep, keep, keep, keep, keep, *controls(True)
    except sim.StructureError as exc:
        raise gr.Error(str(exc), print_exception=False) from exc
    except FloatingPointError as exc:
        raise gr.Error("The simulation became unstable. Relax the structure first, or lower the temperature.",
                       print_exception=False) from exc
    final = scene(thin(list(zip(result.rows, result.frames))), title, "done", dynamics)
    for frame in result.frames:  # only the 3D view needs these
        frame.info.pop("bonds", None)
        frame.info.pop("first_energy", None)
    # Show the full trajectory at once; the plots and files take a moment more.
    yield final, summary(result, task, steps, timestep, cell), keep, keep, keep, keep, keep, keep, *controls(False)

    folder = Path(tempfile.mkdtemp())
    stem = f"{compound.model}_{task}"
    write(folder / f"{stem}.xyz", result.frames, format="extxyz")
    with open(folder / f"{stem}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "time_fs", "energy_kJmol_per_molecule", "temperature_K", "max_force_eV_A", "target_temperature_K"])
        w.writerows(result.rows)
    files = [str(folder / f"{stem}.xyz"), str(folder / f"{stem}.csv")]
    if task in ("relax", "relax_cell"):
        last = result.frames[-1].copy()
        last.arrays.pop("forces", None)
        write(folder / f"{stem}_final.cif", last)
        files.append(str(folder / f"{stem}_final.cif"))
    fig = plots(result, task)
    data = None
    if task == "nvt":
        # The first half of the run is left out: the crystal is still warming up.
        half = result.frames[len(result.frames) // 2:]
        data = sim.rdf(half[::max(1, -(-len(half) // 50))])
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
    yield (keep, keep, gr.update(value=fig, visible=fig is not None), gr.update(value=files, visible=True),
           data, gr.update(visible=data is not None), gr.update(choices=choices, value=pair), rdf_plot(data, pair, inside),
           *controls(False))
    if fig is not None:
        plt.close(fig)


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
                temperature = gr.Slider(25, 500, value=300, step=5, label="Temperature (K)",
                                        info="You can move it while the simulation runs")
                steps = gr.Slider(500, 20000, value=4000, step=500, label="Steps")
                timestep = gr.Slider(0.25, 1.0, value=0.5, step=0.25, label="Time step (fs)")
            size = gr.Radio(list(SIZES), value="14 Å", label="Repeat the cell until it is this thick",
                            info="The RDF is valid up to half of this. Larger cells run more slowly.")
            with gr.Row():
                go = gr.Button("Run", variant="primary", min_width=100)
                halt = gr.Button("Stop", visible=False, min_width=100)
        with gr.Column(scale=4, min_width=320):
            view = gr.HTML()
            feed = gr.JSON(visible="hidden")
            text = gr.Markdown(INTRO)
            plot = gr.Plot(show_label=False, visible=False)
            rdf_state = gr.State()
            with gr.Group(visible=False) as rdf_box:
                pair = gr.Dropdown([sim.CENTRES], value=sim.CENTRES, label="Radial distribution function",
                                   info="Average over the second half of the run")
                inside = gr.Checkbox(value=False, label="Include pairs inside the same molecule")
            rdf_fig = gr.Plot(show_label=False, visible=False)
            files = gr.File(label="Trajectory (opens in OVITO) and log", file_count="multiple", visible=False)
    with gr.Accordion("What these models can and cannot do", open=False):
        gr.Markdown(
            "Each model knows one compound, near the crystals it was trained on. It does not describe reactions, "
            "mixtures or isolated molecules, and short runs are for exploring, not for publication.\n\n"
            "The acridine model was trained without stress data, so take its cell relaxations with care.\n\n"
            "Energies are potential energies. They do not include the thermal and entropy effects that decide "
            "which polymorph is stable at a given temperature.\n\n"
            "Please cite [MolCryst-MLIPs](https://doi.org/10.1021/acs.jctc.6c00735); for acridine, "
            "[arXiv:2610.37597](https://arxiv.org/abs/2610.37597). The models are run with "
            "[TurboMACE](https://arxiv.org/abs/2612.15932)."
        )

    name.change(structure_choices, name, [choice, upload], show_progress="hidden")
    choice.change(lambda c: gr.update(visible=c == UPLOAD), choice, upload, show_progress="hidden")
    task.change(lambda t: [gr.update(visible=TASKS[t] == "nvt")] * 2, task, [md, size], show_progress="hidden")
    for event in (demo.load, choice.change, upload.change, size.change, task.change):
        event(preview, [name, choice, upload, size, task], [view, text], show_progress="hidden")
    for control in (pair, inside):
        control.input(rdf_plot, [rdf_state, pair, inside], rdf_fig, show_progress="hidden")
    feed.change(None, feed, None, js=SEND)
    temperature.release(change_temperature, temperature, None, queue=False, show_progress="hidden")
    halt.click(stop, None, None, queue=False, show_progress="hidden")
    go.click(simulate, [name, choice, upload, task, temperature, steps, timestep, size, pair, inside],
             [feed, text, plot, files, rdf_state, rdf_box, pair, rdf_fig, go, halt],
             concurrency_limit=2, show_progress="hidden").failure(
        lambda: (gr.update(interactive=True), gr.update(visible=False)), None, [go, halt], show_progress="hidden")

if __name__ == "__main__":
    # Server-side rendering, on by default in Spaces, leaves this page blank there.
    threading.Thread(target=convert_all, daemon=True).start()
    demo.queue(max_size=20).launch(theme=THEME, ssr_mode=False)
