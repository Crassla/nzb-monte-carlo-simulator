import time
from dataclasses import dataclass
from typing import Callable, Optional

from PySide6.QtCore import QThread, Signal

from .models import SimulationParams


@dataclass(frozen=True)
class ProgressUpdate:
    completed: int
    total: int
    elapsed_seconds: float
    eta_seconds: Optional[float]  # None until enough progress has been made to estimate


def run_simulation(
    params: SimulationParams,
    progress_callback: Callable[[ProgressUpdate], None],
    is_cancelled: Callable[[], bool],
) -> dict:
    """Runs the Monte Carlo simulation.

    THIS IS THE FUNCTION TO REPLACE WITH THE REAL BACKEND.

    progress_callback is safe to call from this worker thread: SimulationWorker
    forwards it straight to a Qt signal, and Qt queues the delivery onto the GUI
    thread automatically. Call it at a reasonable cadence (not every single
    simulated tournament) to avoid flooding the event loop.

    is_cancelled should be polled between units of work so a future Cancel
    button can stop a run early; there's no such button yet, but wiring the
    parameter now avoids a signature change later. Hello World!

    Returns an opaque dict describing the result; SimulationWorker forwards it
    to the UI unchanged.
    """
    total = params.num_simulations
    start = time.monotonic()

    # --- MOCK IMPLEMENTATION BELOW: delete when wiring the real backend ---
    chunk = max(1, total // 100)  # ~100 progress updates regardless of scale
    completed = 0
    while completed < total:
        if is_cancelled():
            break
        completed = min(completed + chunk, total)
        elapsed = time.monotonic() - start
        eta = (elapsed / completed * (total - completed)) if completed > 0 else None
        progress_callback(
            ProgressUpdate(
                completed=completed,
                total=total,
                elapsed_seconds=elapsed,
                eta_seconds=eta,
            )
        )
        time.sleep(0.03)
    # --- END MOCK IMPLEMENTATION ---

    return {
        "params": params,
        "completed": completed,
        "elapsed_seconds": time.monotonic() - start,
    }


class SimulationWorker(QThread):
    """Runs run_simulation() on a background thread and re-emits progress and
    completion as Qt signals. Qt delivers signals via a queued connection
    whenever the emitting thread differs from the receiving thread, so slots
    connected to these signals run on the GUI thread and can safely touch
    widgets.
    """

    progress = Signal(object)  # ProgressUpdate
    finished_ok = Signal(dict)  # result dict from run_simulation
    failed = Signal(str)  # error message

    def __init__(self, params: SimulationParams, parent=None):
        super().__init__(parent)
        self._params = params
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def run(self):
        try:
            result = run_simulation(
                self._params,
                progress_callback=self.progress.emit,
                is_cancelled=lambda: self._cancelled,
            )
            self.finished_ok.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))
