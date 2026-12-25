"""Main window: welcome page and main page (interface.md)."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QMainWindow, QPushButton, QSplitter,
    QStackedWidget, QVBoxLayout, QWidget,
)

from selfjnd.inference.propagation import PropagationError, propagate
from selfjnd.model.colorimetry import InvalidParameters
from selfjnd.model.parameters import KINDS, SESSION
from selfjnd.session.engine import SessionEngine, SessionRefused
from selfjnd.ui import theme
from selfjnd.ui.chain_widget import EXPLANATION, ChainWidget
from selfjnd.ui.data_panel import DataPanel
from selfjnd.ui.dialogs import error_box, question_box
from selfjnd.ui.edit_dialog import EditDialog
from selfjnd.ui.graph_window import GraphWindow
from selfjnd.ui.labels import KIND_LABELS, count_text
from selfjnd.ui.propagation_window import PropagationWindow
from selfjnd.ui.session_window import SessionWindow
from selfjnd.ui.tree_panel import TreePanel
from selfjnd.ui.welcome import WelcomePage

class MainWindow(QMainWindow):
    def __init__(self, database):
        super().__init__()
        self._database = database
        self._open_windows = []
        self.setWindowTitle("SelfJND")
        self._chain = ChainWidget()
        self._tree = TreePanel(database)
        self._data = DataPanel(database)
        self._refresh_button = QPushButton("Refresh")
        self._welcome_button = QPushButton("Welcome page")
        self._pages = QStackedWidget()
        self._welcome = WelcomePage(database.folder)
        self._main_page = self._build_main_page()
        self._pages.addWidget(self._welcome)
        self._pages.addWidget(self._main_page)
        self.setCentralWidget(self._pages)
        self._connect()
        self._tree.refresh()
        self.resize(1200, 780)

    def _build_main_page(self):
        explanation = QLabel(EXPLANATION)
        explanation.setWordWrap(True)
        splitter = QSplitter()
        splitter.addWidget(self._tree)
        splitter.addWidget(self._data)
        splitter.setSizes([520, 680])
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(self._chain)
        layout.addWidget(explanation)
        layout.addLayout(self._tool_row())
        layout.addWidget(splitter, 1)
        return page

    def _tool_row(self):
        schemes = QComboBox()
        schemes.addItems(theme.SCHEMES)
        schemes.setCurrentText(theme.current_name())
        schemes.currentTextChanged.connect(self._change_scheme)
        row = QHBoxLayout()
        for widget in (self._refresh_button, self._welcome_button):
            row.addWidget(widget)
        row.addStretch(1)
        row.addWidget(QLabel("Color scheme"))
        row.addWidget(schemes)
        return row

    def _connect(self):
        self._welcome.closed.connect(lambda: self._pages.setCurrentWidget(self._main_page))
        self._welcome_button.clicked.connect(
            lambda: self._pages.setCurrentWidget(self._welcome))
        self._refresh_button.clicked.connect(lambda: self.refresh())
        self._tree.element_selected.connect(self._show_element)
        self._tree.creation_requested.connect(self._create)
        self._data.edit_requested.connect(self._edit)
        self._data.duplicate_requested.connect(self._duplicate)
        self._data.delete_requested.connect(self._ask_deletion)
        self._data.session_requested.connect(self._run_session)
        self._data.propagation_requested.connect(self._propagate)
        self._data.graph_requested.connect(self._show_graph)

    # Display

    def _change_scheme(self, name):
        theme.apply(name)
        self._database.set_preference("color_scheme", name)

    def _show_element(self, element_id):
        self._data.show_element(element_id)
        element = None if element_id is None else self._database.element(element_id)
        self._chain.set_current_kind(element.kind if element else None)

    def refresh(self, selected_id=None):
        """Read all the local data again."""
        self._tree.refresh(selected_id)
        self._show_element(self._tree.selected_id())

    # Other windows: while one is open, data can be read but not changed

    def _open(self, window):
        self._open_windows.append(window)
        window.finished.connect(lambda _: self._on_window_closed(window))
        self._update_actions()
        window.show()

    def _on_window_closed(self, window):
        if window in self._open_windows:
            self._open_windows.remove(window)
            window.deleteLater()
        self._update_actions()

    def _update_actions(self):
        is_alone = not self._open_windows
        self._tree.set_actions_enabled(is_alone)
        self._data.set_actions_enabled(is_alone)
        self._welcome_button.setEnabled(is_alone)

    def _show_error(self, title, text):
        self._open(error_box(title, text))

    def closeEvent(self, event):
        """Closing the main page closes the software, running session included."""
        for window in list(self._open_windows):
            window.close()
        super().closeEvent(event)

    # Actions on the elements

    def _create(self, kind, parent_id):
        element_id = self._database.create(kind, parent_id)
        if kind == SESSION and not self._compute_prior_uncertainties(element_id):
            self._database.delete(element_id)
            element_id = parent_id
        self.refresh(element_id)

    def _compute_prior_uncertainties(self, session_id):
        """A new session shows the prior uncertainties, computed at once."""
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            posterior = propagate(
                self._database.chain_priors(session_id),
                self._database.session_settings(session_id),
                self._database.answers(session_id),
            )
        except PropagationError as error:
            self._show_error("The session cannot be created", str(error))
            return False
        finally:
            QApplication.restoreOverrideCursor()
        self._database.save_posterior(session_id, posterior)
        return True

    def _edit(self, element_id):
        dialog = EditDialog(self._database, self._database.element(element_id))
        dialog.changed.connect(self.refresh)
        self._open(dialog)

    def _duplicate(self, element_id):
        self.refresh(self._database.duplicate(element_id))

    def _ask_deletion(self, element_id):
        element = self._database.element(element_id)
        counts = self._database.count_descendants(element_id)
        threatened = [count_text(kind, counts[kind]) for kind in KINDS if counts[kind]]
        text = f"Delete the {KIND_LABELS[element.kind].lower()} “{element.name}”?"
        if threatened:
            text += "\n\nThis also deletes: " + ", ".join(threatened) + "."
        self._open(question_box("Delete", text, lambda: self._delete(element_id)))

    def _delete(self, element_id):
        self._database.delete(element_id)
        self._tree.setCurrentItem(None)
        self.refresh()

    # Actions on the sessions

    def _run_session(self, session_id):
        try:
            engine = SessionEngine(self._database.chain_priors(session_id),
                                   self._database.session_settings(session_id))
        except (SessionRefused, InvalidParameters) as error:
            self._show_error("The session is refused", str(error))
            return
        window = SessionWindow(self._database, session_id, engine)
        window.problem.connect(lambda text: self._show_error("Session stopped", text))
        window.finished.connect(lambda _: self.refresh())
        window.setScreen(self.screen())
        self._open(window)

    def _show_graph(self, session_id):
        try:
            self._open(GraphWindow(self._database, session_id))
        except InvalidParameters as error:
            self._show_error("The graph cannot be drawn", str(error))

    def _propagate(self, session_id):
        window = PropagationWindow(self._database, session_id)
        window.propagated.connect(lambda _: self.refresh())
        window.problem.connect(lambda text: self._show_error("Uncertainties", text))
        self._open(window)
