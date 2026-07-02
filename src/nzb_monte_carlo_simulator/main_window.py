from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget, QDoubleSpinBox,
)

from .models import DrawType, SimulationParams
from .simulation_runner import ProgressUpdate, SimulationWorker
from .validation import validate_inputs


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Nzb Monte Carlo Simulator")
        self._worker: SimulationWorker | None = None

        self._build_ui()
        self._wire_signals()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)

        form = QFormLayout()
        form.setFieldGrowthPolicy(QFormLayout.FieldsStayAtSizeHint)

        # Round 1 Draw
        self.draw_type_combo = QComboBox()
        self.draw_type_combo.addItems([d.value for d in DrawType])
        form.addRow("Round 1 Draw:", self.draw_type_combo)

        # Imps per board Range (min/max side by side)
        imps_row = QHBoxLayout()

        self.imps_min_spin = QDoubleSpinBox()
        self.imps_min_spin.setRange(-100, 100.0)
        self.imps_min_spin.setValue(0.0)
        self.imps_min_spin.setSingleStep(0.5)  # The amount the value changes per arrow click

        self.imps_max_spin = QDoubleSpinBox()
        self.imps_max_spin.setRange(-100, 100.0)
        self.imps_max_spin.setValue(25.0)
        self.imps_max_spin.setSingleStep(0.5)

        imps_row.addWidget(QLabel("min"))
        imps_row.addWidget(self.imps_min_spin)
        imps_row.addWidget(QLabel("max"))
        imps_row.addWidget(self.imps_max_spin)
        imps_row.addStretch()

        form.addRow("Imps per board Range:", imps_row)

        # Number of teams / rounds / boards per round - tight group
        counts_group = QGroupBox()
        counts_form = QFormLayout(counts_group)
        self.num_teams_spin = QSpinBox()
        self.num_teams_spin.setRange(2, 9999)
        self.num_teams_spin.setValue(8)
        self.num_rounds_spin = QSpinBox()
        self.num_rounds_spin.setRange(1, 999)
        self.num_rounds_spin.setValue(7)
        self.boards_per_round_spin = QSpinBox()
        self.boards_per_round_spin.setRange(1, 999)
        self.boards_per_round_spin.setValue(8)
        counts_form.addRow("Number of teams:", self.num_teams_spin)
        counts_form.addRow("Number of rounds:", self.num_rounds_spin)
        counts_form.addRow("Boards per round:", self.boards_per_round_spin)
        form.addRow(counts_group)

        # VP Scale (file selector)
        vp_scale_row = QHBoxLayout()
        self.vp_scale_edit = QLineEdit()
        self.vp_scale_edit.setPlaceholderText("(default: bundled wbf scale)")
        self.vp_scale_edit.setReadOnly(True)
        vp_scale_browse_btn = QPushButton("Browse...")
        vp_scale_browse_btn.clicked.connect(self._on_browse_vp_scale)
        vp_scale_row.addWidget(self.vp_scale_edit)
        vp_scale_row.addWidget(vp_scale_browse_btn)
        form.addRow("VP Scale (wbf default):", vp_scale_row)

        # Number of simulations (thousands)
        self.num_sims_spin = QSpinBox()
        self.num_sims_spin.setRange(1, 100000)
        self.num_sims_spin.setValue(10)
        form.addRow("Number of simulations (thousands):", self.num_sims_spin)

        # DB Filename (optional)
        self.db_filename_edit = QLineEdit()
        self.db_filename_edit.setPlaceholderText("optional")
        form.addRow("DB Filename (optional):", self.db_filename_edit)

        root_layout.addLayout(form)

        # Run / Open Folder / Quit button row
        button_row = QHBoxLayout()
        self.run_button = QPushButton("Run")
        self.open_folder_button = QPushButton("Open Folder")
        self.quit_button = QPushButton("Quit")
        button_row.addWidget(self.run_button)
        button_row.addWidget(self.open_folder_button)
        button_row.addWidget(self.quit_button)
        root_layout.addLayout(button_row)

        # Output/log panel
        self.output_log = QPlainTextEdit()
        self.output_log.setReadOnly(True)
        self.output_log.setPlaceholderText("Run output will appear here...")
        root_layout.addWidget(self.output_log)

        # Status bar
        self.statusBar().showMessage("Ready.")

    def _wire_signals(self):
        self.run_button.clicked.connect(self._on_run_clicked)
        self.open_folder_button.clicked.connect(self._on_open_folder_clicked)
        self.quit_button.clicked.connect(self.close)

    def _on_browse_vp_scale(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select VP Scale File", "", "All Files (*)")
        if path:
            self.vp_scale_edit.setText(path)

    def _on_open_folder_clicked(self):
        # TODO(backend integration): once the backend contract exists, open the
        # results/output folder for the most recent (or configured) run, likely
        # via QDesktopServices.openUrl() pointing at a directory derived from
        # db_filename or a results dir the backend writes to.
        self.statusBar().showMessage("Open Folder: not yet implemented.")

    def _gather_params(self) -> SimulationParams | None:
        imps_min = self.imps_min_spin.value()
        imps_max = self.imps_max_spin.value()
        result = validate_inputs(
            imps_min=imps_min,
            imps_max=imps_max,
            num_teams=self.num_teams_spin.value(),
            num_rounds=self.num_rounds_spin.value(),
            boards_per_round=self.boards_per_round_spin.value(),
            num_simulations_thousands=self.num_sims_spin.value(),
        )
        if not result.is_valid:
            QMessageBox.warning(self, "Invalid input", "\n".join(result.errors))
            return None

        return SimulationParams(
            draw_type=DrawType(self.draw_type_combo.currentText()),
            imps_min=imps_min,
            imps_max=imps_max,
            num_teams=self.num_teams_spin.value(),
            num_rounds=self.num_rounds_spin.value(),
            boards_per_round=self.boards_per_round_spin.value(),
            vp_scale_path=self.vp_scale_edit.text(),
            num_simulations_thousands=self.num_sims_spin.value(),
            db_filename=self.db_filename_edit.text().strip(),
        )

    def _on_run_clicked(self):
        params = self._gather_params()
        if params is None:
            return

        self._set_inputs_enabled(False)
        self.output_log.clear()
        self.statusBar().showMessage("Starting simulation...")

        self._worker = SimulationWorker(params, parent=self)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished_ok.connect(self._on_finished_ok)
        self._worker.failed.connect(self._on_failed)
        self._worker.finished.connect(self._on_worker_finished)  # QThread's own signal; always fires
        self._worker.start()

    def _set_inputs_enabled(self, enabled: bool):
        for widget in (
            self.draw_type_combo,
            self.imps_min_spin,
            self.imps_max_spin,
            self.num_teams_spin,
            self.num_rounds_spin,
            self.boards_per_round_spin,
            self.vp_scale_edit,
            self.num_sims_spin,
            self.db_filename_edit,
            self.run_button,
        ):
            widget.setEnabled(enabled)

    def _on_progress(self, update: ProgressUpdate):
        elapsed_str = self._format_duration(update.elapsed_seconds)
        eta_str = (
            self._format_duration(update.eta_seconds)
            if update.eta_seconds is not None
            else "calculating..."
        )
        self.statusBar().showMessage(
            f"{update.completed} of {update.total} completed "
            f"in {elapsed_str} — expected finish in {eta_str}"
        )

    def _on_finished_ok(self, result: dict):
        params: SimulationParams = result["params"]
        lines = [
            "Simulation complete.",
            f"  Round 1 Draw: {params.draw_type.value}",
            f"  Imps per board Range: {params.imps_min}-{params.imps_max}",
            f"  Number of teams: {params.num_teams}",
            f"  Number of rounds: {params.num_rounds}",
            f"  Boards per round: {params.boards_per_round}",
            f"  VP Scale: {params.vp_scale_path or '(default: wbf)'}",
            f"  Number of simulations: {params.num_simulations_thousands}k "
            f"({params.num_simulations})",
            f"  DB Filename: {params.db_filename or '(none)'}",
            f"  Elapsed: {self._format_duration(result['elapsed_seconds'])}",
            "",
        ]
        self.output_log.appendPlainText("\n".join(lines))
        self.statusBar().showMessage("Done.")

    def _on_failed(self, message: str):
        self.output_log.appendPlainText(f"ERROR: {message}\n")
        self.statusBar().showMessage("Simulation failed.")
        QMessageBox.critical(self, "Simulation failed", message)

    def _on_worker_finished(self):
        self._set_inputs_enabled(True)
        self._worker = None

    @staticmethod
    def _format_duration(seconds: float) -> str:
        seconds = int(seconds)
        m, s = divmod(seconds, 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
