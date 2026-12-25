"""Progress of the offline propagation (interface.md, "DonnéesP")."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog, QLabel, QProgressBar, QPushButton, QVBoxLayout

from selfjnd.inference.propagation import PropagationCancelled, propagate
from selfjnd.ui.tasks import BackgroundTask

class PropagationWindow(QDialog):
    """The stored results are only replaced after a complete success."""

    propagated = Signal(int)
    problem = Signal(str)
    _progressed = Signal(int)

    def __init__(self, database, session_id):
        super().__init__()  # no parent: the main page must stay accessible
        self._database = database
        self._session_id = session_id
        self._is_cancelled = False
        self.setWindowTitle("Updating the uncertainties")
        self._bar = QProgressBar()
        self._progressed.connect(self._bar.setValue)
        name = database.element(session_id).name
        cancel = QPushButton("Cancel and keep the previous values")
        cancel.setAutoDefault(False)
        cancel.clicked.connect(self.reject)
        layout = QVBoxLayout(self)
        for widget in (QLabel(f"Propagating all uncertainties of {name}…"), self._bar, cancel):
            layout.addWidget(widget)
        self.setMinimumWidth(420)
        self._start()

    def _start(self):
        priors = self._database.chain_priors(self._session_id)
        settings = self._database.session_settings(self._session_id)
        answers = self._database.answers(self._session_id)
        self._task = BackgroundTask(lambda: propagate(
            priors, settings, answers, self._report, lambda: self._is_cancelled), self)
        self._task.succeeded.connect(self._save)
        self._task.failed.connect(self._on_failure)
        self._task.start()

    def _report(self, done, total):
        """Called from the computing threads."""
        if 100 * done // total != 100 * (done - 1) // total:
            self._progressed.emit(100 * done // total)

    def _save(self, posterior):
        if self._is_cancelled:
            return
        self._database.save_posterior(self._session_id, posterior)
        self._task.wait()  # a thread must not be destroyed before its very end
        self.propagated.emit(self._session_id)
        self.accept()

    def _on_failure(self, error):
        if not isinstance(error, PropagationCancelled):
            self.problem.emit(f"The uncertainties could not be updated; the previous values "
                              f"were kept.\n\n{error or type(error).__name__}")
            self.reject()

    def reject(self):
        """Cancel, Escape or closing the window."""
        self._is_cancelled = True
        self._task.wait()
        super().reject()
