"""Description of the selected element and its actions ("DonnéesP" in interface.md)."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox, QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget,
)

from selfjnd.model.parameters import SESSION
from selfjnd.ui.data_report import describe

EMPTY_TEXT = "Select or create an element in the list."

class DataPanel(QWidget):
    # Each signal carries the id of the displayed element.
    edit_requested = Signal(int)
    delete_requested = Signal(int)
    duplicate_requested = Signal(int)
    session_requested = Signal(int)
    propagation_requested = Signal(int)
    graph_requested = Signal(int)

    def __init__(self, database):
        super().__init__()
        self._database = database
        self._element = None
        self._title = QLabel()
        self._text = QTextBrowser()
        self._numerical = QCheckBox("Show the numerical parameters")
        self._numerical.toggled.connect(self.refresh)

        self._common_bar, self._common_buttons = self._button_bar([
            ("Edit", self.edit_requested),
            ("Duplicate", self.duplicate_requested),
            ("Delete", self.delete_requested),
        ])
        self._session_bar, self._session_buttons = self._button_bar([
            ("Start the session", self.session_requested),
            ("Update the uncertainties", self.propagation_requested),
            ("Graph", self.graph_requested),
        ])
        layout = QVBoxLayout(self)
        for widget in (self._title, self._common_bar, self._session_bar,
                       self._numerical, self._text):
            layout.addWidget(widget)
        self.show_element(None)

    def _button_bar(self, actions):
        bar = QWidget()
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(0, 0, 0, 0)
        buttons = []
        for text, signal in actions:
            button = QPushButton(text)
            button.clicked.connect(lambda _=False, s=signal: s.emit(self._element.id))
            layout.addWidget(button)
            buttons.append(button)
        layout.addStretch(1)
        return bar, buttons

    def show_element(self, element_id):
        self._element = None if element_id is None else self._database.element(element_id)
        self.refresh()

    def refresh(self):
        """Read the data of the displayed element again."""
        if self._element is not None:  # it may have changed or disappeared
            self._element = self._database.element(self._element.id)
        is_session = self._element is not None and self._element.kind == SESSION
        self._common_bar.setVisible(self._element is not None)
        self._session_bar.setVisible(is_session)
        self._numerical.setVisible(is_session)
        if self._element is None:
            self._title.setText("")
            self._text.setHtml(f"<p>{EMPTY_TEXT}</p>")
            return
        self._title.setText(f"<h2>{self._element.name}</h2>")
        if is_session:
            has_trials = bool(self._database.trials(self._element.id))
            self._session_buttons[0].setText(
                "Continue the session" if has_trials else "Start the session")
        self._show_report()

    def _show_report(self):
        position = self._text.verticalScrollBar().value()
        self._text.setHtml(
            describe(self._database, self._element, self._numerical.isChecked()))
        self._text.verticalScrollBar().setValue(position)

    def set_actions_enabled(self, enabled):
        for button in self._common_buttons + self._session_buttons:
            button.setEnabled(enabled)
