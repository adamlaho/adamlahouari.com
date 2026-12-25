"""MolCryst Lab: run the MolCryst-MLIPs potentials from a browser."""

from __future__ import annotations



GPU_SECONDS = 75  # one booking; it can serve several runs


try:
    import spaces  # ZeroGPU; must be imported before torch

    gpu = spaces.GPU(duration=GPU_SECONDS)
except ImportError:
    def gpu(fn):
        return fn

import base64
import contextvars
import csv
import html
import json
import os
import pickle
import queue
import subprocess
import sys
import tempfile
import threading
import time
from importlib.util import find_spec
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

# False when the app is tried on an ordinary computer; "GPU" runs then use its processor.
HAS_GPU = bool(os.environ.get("SPACES_ZERO_GPU")) or torch.cuda.is_available()

# There is no TurboMACE for Mac; mace-torch does the work there.
HAS_TURBO = find_spec("turbomace") is not None

TASKS = {
    "Molecular dynamics (NVT)": "nvt",
    "Relax atoms": "relax",
    "Relax atoms and cell": "relax_cell",
    "Energy and forces": "energy",
}
UPLOAD = "Upload my own"
FORCE_LIMITS = [0.1, 0.05, 0.02, 0.01, 0.005, 0.001]  # eV/A
STRESS_LIMITS = [0.5, 0.2, 0.1, 0.05, 0.01]  # GPa
SIZES = {"No repeat": 0.0, "9 Å": 9.0, "14 Å": 14.0, "20 Å": 20.0}
VIEWER = (sim.HERE / "viewer.html").read_text(encoding="utf-8")
INTRO = (
    "Press Run and watch it move as it is computed. Each run asks Hugging Face for a free GPU, which can take a moment."
)
WORK = Path(tempfile.gettempdir()) / "molcryst-lab"
WORK.mkdir(exist_ok=True)
RUN_GPU, RUN_CPU = 45.0, 120.0  # longest run on each, in seconds
KEEP_GPU = 20.0  # how long a GPU waits for the next setup of the same visitor
VIOLET, PINK = "#57068c", "#c2255c"

plt.rcParams.update({
    "font.size": 22, "axes.titlesize": 22, "axes.labelsize": 22, "xtick.labelsize": 22,
    "ytick.labelsize": 22, "legend.fontsize": 22, "axes.spines.top": False, "axes.spines.right": False,
})


def scene(pairs, note: str, mode: str, dynamics: bool) -> dict:
    """What the 3D view needs to draw some (row, frame) pairs. Numbers only."""
    first = pairs[0][1]
    start = first.info.get("first_energy", 0.0)
    # Keep the crystal in its box: a drift of the whole crystal means nothing here.
    home = first.info.get("centre")
    place = lambda f: f.positions if home is None else f.positions - f.positions.mean(axis=0) + home
    return {
        "mode": mode, "title": note, "dynamics": dynamics,
        "symbols": first.get_chemical_symbols(),
        # Molecules are whole, so a bond longer than 2.2 A here is one through the cell wall.
        "bonds": first.info["bonds"],
        # Hundredths of an angstrom as 16-bit integers: small, and finer than the eye can see.
        "frames": [base64.b64encode(np.round(place(f) * 100).astype("<i2").tobytes()).decode() for _, f in pairs],
        # Thousandths of an eV/A, for the arrows. Left out before a run, when there are none.
        "forces": [base64.b64encode(np.clip(np.round(f.arrays["forces"] * 1000), -32767, 32767).astype("<i2").tobytes()).decode()
                   for _, f in pairs if "forces" in f.arrays],
        "cells": [np.round(f.cell.array, 3).tolist() for _, f in (pairs if not dynamics else pairs[-1:])],
        # step, time (ps), energy change, temperature, largest force, target (temperature or force)
        "rows": [[r[0], round(r[1] / 1000, 4), round(r[2] - start, 3), round(r[3], 1), round(r[4], 4), r[5], round(r[6], 4), r[7]] for r, _ in pairs],
    }


def visible_bonds(atoms) -> list:
    return [p for p in sorted(sim.bonds(atoms)) if np.linalg.norm(atoms.positions[p[0]] - atoms.positions[p[1]]) < 2.2]


def thin(pairs) -> list:
    """Large cells get fewer frames, to keep the page light. The download has them all."""
    every = max(1, -(-len(pairs) // min(400, max(100, 200_000 // len(pairs[0][1])))))
    return pairs[::every]


def viewer(data: dict) -> str:
    """3D view in a locked frame that loads nothing from other sites. Later scenes reach it as messages."""
    # "</" must not appear inside a script element.
    page = VIEWER.replace("/*DATA*/null", json.dumps(data).replace("</", "<\\/"))
    return (
        f'<iframe title="Crystal view" id="crystal" sandbox="allow-scripts" '
        f'style="width:100%;height:680px;border:0;border-radius:6px" srcdoc="{html.escape(page, quote=True)}"></iframe>'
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
    """The crystal, with its repeated cell, before anything is run."""
    if (not choice or choice == UPLOAD) and not upload:
        return {"mode": "empty", "frames": []}, INTRO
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
    data = scene([((0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0), atoms)], f"{name}, starting structure", "still", dynamics)
    return data, f"{note}\n\n{INTRO}"


def first_view(*inputs):
    """The page of the 3D view, made once. Later crystals are sent to it, so its settings stay."""
    data, text = preview(*inputs)
    return viewer(data), text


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
        axes[1].axhline(rows[0, 5], color="0.4", ls="--", lw=1.5)
        axes[1].set(xlabel=label, ylabel="Largest force (eV/Å)")
    for ax in axes:
        ax.set_box_aspect(1)
        ax.locator_params(axis="x", nbins=4)
    return fig


def summary(result: sim.Result, task: str, steps: int, timestep: float, start_cell) -> str:
    first, last = result.rows[0], result.rows[-1]
    n = len(result.frames[0])
    lines = [f"**{result.molecules} molecules, {n} atoms**, finished in {result.seconds:.0f} s. {result.engine}"]
    if task == "energy":
        lines.append(f"Energy: {last[2]:.2f} kJ/mol per molecule, on the energy scale of the model. "
                     f"Largest force: {last[4]:.3f} eV/Å.")
    elif task == "nvt":
        half = np.array(result.rows)[len(result.rows) // 2:]
        lines.append(f"{last[1] / 1000:.2f} ps in steps of {timestep} fs. "
                     f"Mean temperature in the second half: {half[:, 3].mean():.0f} K.")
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
            limits = f"{last[5]:g} eV/Å" + (f" and {last[7]:g} GPa" if last[7] else "")
            lines.append(f"It is not fully relaxed: the target is {limits}. Allow more steps, or a larger limit.")
        else:
            lines.append(f"Relaxed: every force is below {last[5]:g} eV/Å" + (f" and the stress is below {last[7]:g} GPa." if last[7] else "."))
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
def gpu_session(files, task):
    """One GPU booking. Prepares the model, then runs the jobs sent to it until it is closed.

    Changing the setup and running again can so reuse the GPU: Hugging Face limits
    how many times a day a visitor may ask for one.
    """
    began = time.monotonic()
    dtype = lambda t: "float32" if t == "nvt" else "float64"  # single precision for dynamics, for speed
    gpu_calculator(files, dtype(task))
    job = yield time.monotonic() - began
    while job is not None:
        files, atoms, name, task, options = job
        calc, engine = gpu_calculator(files, dtype(task))
        yield engine
        yield from sim.live(atoms, sim.COMPOUNDS[name], calc, task, **options)
        job = yield None


class GpuSession:
    """Drives a GPU booking from its own thread, so that the visitor never waits for it.

    Sends ("gpu", part) to the queue of the run, and ("ready", None) or ("no gpu", error) once.
    """

    def __init__(self, files, task, events):
        self.files, self.events = files, events
        self.jobs: queue.Queue = queue.Queue()
        self.state, self.deadline = "waiting", 0.0
        self.lock = threading.Lock()
        # The visitor's identity, needed to book a GPU, travels in the context.
        context = contextvars.copy_context()
        threading.Thread(target=context.run, args=(self._drive, task), daemon=True).start()

    def _drive(self, task):
        session = None
        try:
            session = gpu_session(self.files, task)
            used = next(session)
            self.deadline = time.monotonic() + GPU_SECONDS - used
            with self.lock:
                if self.state == "closed":
                    return
                self.state = "ready"
            self.events.put(("ready", None))
            while (job := self._next_job()) is not None:
                part = session.send(job)
                while part is not None:
                    self.events.put(("gpu", part))
                    part = next(session)
        except Exception as exc:
            exc = getattr(exc, "exception", exc)  # the error inside a ZeroGPU task
            print(f"GPU: {exc!r}", flush=True)
            if self.state == "waiting" and type(exc).__name__ == "ZeroGPUTaskAborted" and self.files[1]:
                CONVERTED["no turbo on gpu"] = "the GPU process stopped"
            self.events.put(("no gpu", exc))
        finally:
            with self.lock:
                self.state = "closed"
            if session is not None:
                session.close()

    def _next_job(self):
        try:
            return self.jobs.get(timeout=max(0.1, min(KEEP_GPU, self.left())))
        except queue.Empty:
            with self.lock:  # a job may have arrived just now
                if self.jobs.empty():
                    self.state = "closed"
                    return None
            return self.jobs.get()

    def left(self) -> float:
        return self.deadline - time.monotonic() - 4

    def run(self, job, events) -> bool:
        """Start a job on this GPU, if it is still open and has time for it."""
        with self.lock:
            if self.state != "ready" or self.left() < 12:
                return False
            self.events = events
            files, atoms, name, task, options = job
            self.jobs.put((files, atoms, name, task, {**options, "budget": min(RUN_GPU, self.left())}))
            return True

    def close(self):
        with self.lock:
            self.state = "closed"
        self.jobs.put(None)


SESSIONS: dict[str, GpuSession] = {}


def processors() -> int:
    """CPU cores this app may use, which can be fewer than the machine has."""
    n = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    try:
        quota, period = Path("/sys/fs/cgroup/cpu.max").read_text().split()
        n = min(n, max(1, round(int(quota) / int(period))))
    except (OSError, ValueError):
        pass
    return min(n, 16)


class CpuRun:
    """A run on the processor, in its own process. Sends ("cpu", part) to the queue of the run."""

    def __init__(self, job, events):
        env = {**os.environ, "OMP_NUM_THREADS": str(processors())}
        self.stopped = False
        self.process = subprocess.Popen([sys.executable, str(sim.HERE / "worker.py"), "run"], env=env,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        threading.Thread(target=self._read, args=(job, events), daemon=True).start()

    def _read(self, job, events):
        try:
            with self.process as process:
                pickle.dump(job, process.stdin)
                process.stdin.close()
                while True:
                    part = pickle.load(process.stdout)
                    if self.stopped:
                        return
                    events.put(("cpu", part))
                    if isinstance(part, (dict, Exception)):
                        return
        except Exception as exc:
            if not self.stopped:
                events.put(("cpu", RuntimeError(f"The CPU run stopped: {exc!r}")))

    def stop(self):
        self.stopped = True
        self.process.kill()


def model_file(name: str) -> str:
    from huggingface_hub import hf_hub_download

    return hf_hub_download(sim.REPO, f"models/{sim.COMPOUNDS[name].model}.model")


CONVERTING = {name: threading.Lock() for name in sim.COMPOUNDS}
CONVERTED: dict = {}
WHY: dict = {}  # why a model could not be converted


def turbo_file(name: str, atoms) -> str | None:
    """The model converted for TurboMACE and checked, or None if that did not work. Done once per model."""
    if not HAS_TURBO:
        WHY[name] = "it is not installed on this computer"
        return None
    with CONVERTING[name]:
        if name not in CONVERTED:
            stem = sim.COMPOUNDS[name].model
            structure, out = WORK / f"{stem}_check.xyz", WORK / f"{stem}.tmace"
            write(structure, atoms, format="extxyz")
            job = subprocess.run([sys.executable, str(sim.HERE / "worker.py"), "export", model_file(name), str(structure), str(out)],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            print(job.stdout, flush=True)
            CONVERTED[name] = str(out) if job.returncode == 0 else None
            if job.returncode:
                WHY[name] = (job.stdout.strip().splitlines() or [f"exit code {job.returncode}"])[-1][:300]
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


def simulate(name, choice, upload, task_label, temperature, steps, timestep, size, pair, inside, fmax, smax, relax_steps,
             request: gr.Request):
    keep = gr.update()

    def show(feed=keep, text=keep, running=True):
        return feed, text, keep, keep, keep, keep, keep, keep, gr.update(interactive=not running), gr.update(visible=running)

    compound = sim.COMPOUNDS[name]
    task = TASKS[task_label]
    dynamics = task == "nvt"
    try:
        atoms = starting_atoms(name, choice, upload, size, task)
        first = next((sim.load_structure(name, x) for x in sim.list_structures(name)[:1]), None)
        first = starting_atoms(name, choice, upload, "No repeat", task) if first is None else first
    except sim.StructureError as exc:
        raise gr.Error(str(exc), print_exception=False) from exc
    # The sliders set these limits too; the API must respect them as well.
    temperature = float(np.clip(temperature, 10, 500))
    steps = int(np.clip(steps, 10, 20000) if dynamics else np.clip(relax_steps, 10, 1000))
    fmax = float(np.clip(fmax, 0.001, 0.5))
    smax = float(np.clip(smax, 0.01, 1.0))
    timestep = float(np.clip(timestep, 0.25, 1.0))
    key = control_file(request)
    Path(key).unlink(missing_ok=True)
    options = {"temperature": temperature, "steps": steps, "timestep": timestep, "fmax": fmax, "smax": smax,
               "control": key}
    title = f"{name}, {task_label.lower()}"
    cell = atoms.cell.copy()
    result = sim.Result(molecules=sim.count_molecules(atoms, compound))
    size_text = f"**{result.molecules} molecules, {len(atoms)} atoms.** "
    hint = "\n\nMove the temperature slider to heat or cool the crystal while it runs." if dynamics else ""

    yield (keep, size_text + "Loading the model.", gr.update(visible=False), gr.update(visible=False), None,
           gr.update(visible=False), keep, gr.update(visible=False), gr.update(interactive=False), gr.update(visible=True))

    tmace = turbo_file(name, first)
    files = (model_file(name), tmace)
    gpu_files = (files[0], None if "no turbo on gpu" in CONVERTED else tmace)
    events: queue.Queue = queue.Queue()
    start = time.monotonic()
    # Small tasks are quick on the CPU, so they do not use up the visitor's GPU runs.
    source = "gpu" if dynamics or (task != "energy" and len(atoms) > 150) else "cpu"
    session, cpu = SESSIONS.get(key), None
    job = (gpu_files, atoms, name, task, options)
    waiting = False
    if source == "cpu":
        cpu = CpuRun((files, atoms, name, task, {**options, "budget": RUN_CPU}), events)
    elif not (session and session.run(job, events)):  # no GPU kept from the last run
        waiting = True
        SESSIONS[key] = session = GpuSession(gpu_files, task, events)
        yield show(text=f"{size_text}{'Waiting for a GPU.' if HAS_GPU else 'Starting.'}")

    links, first_energy = visible_bonds(sim.make_whole(atoms)), None
    step, engine, note = 0, "", ""
    finished = False
    try:
        while True:
            who, part = events.get()
            if who == "ready":
                waiting = False
                start = time.monotonic()
                if not session.run(job, events):
                    raise RuntimeError("The GPU closed before the run began. Please try again.")
                continue
            if who == "no gpu":
                if isinstance(part, FloatingPointError):
                    raise part
                if result.rows:
                    note = "The GPU stopped before the end of the run."
                    result.stopped_early = True
                    break
                waiting = False
                note = f"**No GPU:** {str(part).rstrip('.')}."
                if not tmace:
                    raise RuntimeError(f"No GPU: {part}")
                # The same crystal, on the CPU. TurboMACE made about 5000 atom-steps per second there (56 atoms).
                note += " It runs on the CPU instead, more slowly."
                if len(atoms) > 200:
                    note += " A thinner cell goes faster."
                note += " Sign in to Hugging Face, or come back tomorrow, for more GPU runs."
                source, start = "cpu", time.monotonic()
                cpu = CpuRun((files, atoms, name, task, {**options, "budget": RUN_CPU}), events)
                yield show(text=f"{size_text}{note}")
                continue
            if isinstance(part, Exception):
                raise part
            if isinstance(part, str):
                engine = f"{part} on {'a GPU' if source == 'gpu' and HAS_GPU else 'the CPU'}"
                yield show(text=f"{size_text}Running with {engine}. {note}{hint}")
                continue
            if sim.collect(result, part):
                break
            pairs = [part[1:]] if isinstance(part, tuple) else part
            step = pairs[-1][0][0]
            if first_energy is None:
                first_energy, centre = pairs[0][0][2], pairs[0][1].positions.mean(axis=0)
            for _, frame in pairs:
                frame.info.update(bonds=links, first_energy=first_energy, centre=centre)
            # At most a dozen frames at a time; the full trajectory follows at the end.
            yield show(scene(pairs[::-(-len(pairs) // 12)], title, "live", dynamics))
        finished = True
    except FloatingPointError as exc:
        raise gr.Error("The simulation became unstable. Relax the structure first, or lower the temperature.",
                       print_exception=False) from exc
    except RuntimeError as exc:
        raise gr.Error(f"The run stopped. {exc}", print_exception=False) from exc
    finally:
        if cpu:
            cpu.stop()
        if session and (waiting or not finished):  # the visitor left, or something failed
            ask(request, stop=True)
            session.close()

    result.seconds = time.monotonic() - start
    result.intact = sim.bonds(result.frames[-1]) == sim.bonds(atoms)
    result.engine = engine
    if step > 5:
        result.engine += f": {step / max(0.1, result.seconds):.0f} steps per second"
    result.engine += f". {note}"
    if name in WHY:
        result.engine += f" TurboMACE is not used for this compound ({WHY[name]})."
    if source == "gpu" and HAS_GPU and session.left() > 15:
        result.engine += (f" **The GPU stays yours for {KEEP_GPU:.0f} seconds:** change the setup and press Run "
                          "to use it again.")
    drift = np.linalg.norm(result.frames[-1].positions.mean(axis=0) - result.frames[0].positions.mean(axis=0))
    if dynamics and drift > 1:
        result.engine += f" The whole crystal drifted by {drift:.1f} Å; the 3D view hides this, the files do not."
    final = scene(thin(list(zip(result.rows, result.frames))), title, "done", dynamics)
    for frame in result.frames:  # only the 3D view needs these
        frame.info.pop("bonds", None)
        frame.info.pop("first_energy", None)
        frame.info.pop("centre", None)
    # Show the full trajectory at once; the plots and files take a moment more.
    yield show(final, summary(result, task, steps, timestep, cell), running=False)

    folder = Path(tempfile.mkdtemp())
    stem = f"{compound.model}_{task}"
    write(folder / f"{stem}.xyz", result.frames, format="extxyz")
    with open(folder / f"{stem}.csv", "w", newline="") as f:
        w = csv.writer(f)
        columns = 8 if task == "relax_cell" else 6
        w.writerow(["step", "time_fs", "energy_kJmol_per_molecule", "temperature_K", "max_force_eV_A",
                    "target_temperature_K" if task == "nvt" else "force_limit_eV_A",
                    "max_stress_GPa", "stress_limit_GPa"][:columns])
        w.writerows(r[:columns] for r in result.rows)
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
           gr.update(interactive=True), gr.update(visible=False))
    if fig is not None:
        plt.close(fig)


def structure_choices(name):
    labels = sim.list_structures(name)
    return gr.update(choices=[*labels, UPLOAD], value=labels[0] if labels else UPLOAD), gr.update(visible=not labels)


THEME = gr.themes.Base(
    primary_hue=gr.themes.Color(*["#f6f3fa", "#eee6f5", "#dcc8ec", "#c39fde", "#a56bcb", "#8a3db8", "#57068c", "#4b0579", "#3f0467", "#2f034d", "#1d0b33"]),
    neutral_hue="zinc", font=[gr.themes.GoogleFont("Archivo"), "sans-serif"], radius_size="sm",
)

with gr.Blocks(title="MolCryst Lab", fill_width=True) as demo:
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
            with gr.Group(visible=False) as relax_box:
                fmax = gr.Radio(FORCE_LIMITS, value=0.01, label="Stop when the largest force is below (eV/Å)",
                                info="Smaller is stricter and takes longer")
                smax = gr.Radio(STRESS_LIMITS, value=0.1, visible=False, label="And when the largest stress on the cell is below (GPa)",
                                info="The cell stops changing only when both limits are met")
                relax_steps = gr.Slider(50, 1000, value=300, step=50, label="Most steps allowed")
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
            "Energies are potential energies. They do not include the thermal and entropy effects that decide "
            "which polymorph is stable at a given temperature.\n\n"
            "Please cite [MolCryst-MLIPs](https://doi.org/10.1021/acs.jctc.6c00735); for acridine, "
            "[the acridine paper](https://doi.org/10.1021/acs.cgd.6c01638). The models are run with "
            "[TurboMACE](https://arxiv.org/abs/2612.15932)."
        )

    name.change(structure_choices, name, [choice, upload], show_progress="hidden")
    choice.change(lambda c: gr.update(visible=c == UPLOAD), choice, upload, show_progress="hidden")
    task.change(lambda t: [gr.update(visible=TASKS[t] == "nvt")] * 2 + [gr.update(visible=TASKS[t].startswith("relax")),
                                                                             gr.update(visible=TASKS[t] == "relax_cell")],
                task, [md, size, relax_box, smax], show_progress="hidden")
    demo.load(first_view, [name, choice, upload, size, task], [view, text], show_progress="hidden")
    for event in (choice.change, upload.change, size.change, task.change):
        event(preview, [name, choice, upload, size, task], [feed, text], show_progress="hidden")
    for control in (pair, inside):
        control.input(rdf_plot, [rdf_state, pair, inside], rdf_fig, show_progress="hidden")
    feed.change(None, feed, None, js=SEND)
    temperature.release(change_temperature, temperature, None, queue=False, show_progress="hidden")
    halt.click(stop, None, None, queue=False, show_progress="hidden")
    go.click(simulate, [name, choice, upload, task, temperature, steps, timestep, size, pair, inside, fmax, smax, relax_steps],
             [feed, text, plot, files, rdf_state, rdf_box, pair, rdf_fig, go, halt],
             concurrency_limit=4, show_progress="hidden").failure(
        lambda: (gr.update(interactive=True), gr.update(visible=False)), None, [go, halt], show_progress="hidden")

if __name__ == "__main__":
    # Server-side rendering, on by default in Spaces, leaves this page blank there.
    if HAS_TURBO:
        threading.Thread(target=convert_all, daemon=True).start()
    demo.queue(max_size=20).launch(theme=THEME, ssr_mode=False)
