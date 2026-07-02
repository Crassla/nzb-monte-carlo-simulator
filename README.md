# Nzb Monte Carlo Simulator

Desktop frontend for a bridge tournament Monte Carlo simulator, built with PySide6.
The simulation backend is a separate Python component and is currently mocked —
see [`src/nzb_monte_carlo_simulator/simulation_runner.py`](src/nzb_monte_carlo_simulator/simulation_runner.py)
for the integration point.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run

```bash
nzb-monte-carlo-simulator
# or
python -m nzb_monte_carlo_simulator
```

## Wiring in the real backend

`simulation_runner.run_simulation(params, progress_callback, is_cancelled)` is the
only function that needs to change. Its signature is backend-agnostic:

- `params`: a `models.SimulationParams` built from the UI's input fields.
- `progress_callback`: call periodically (not necessarily every unit of work) with a
  `ProgressUpdate(completed, total, elapsed_seconds, eta_seconds)`.
- `is_cancelled`: poll between units of work; return early if `True`.
- Return value: an opaque `dict` describing the result; the caller (`SimulationWorker`)
  forwards it unchanged to the UI.

Everything between the `MOCK IMPLEMENTATION` markers in that function is what gets
replaced by a call into the real engine.
