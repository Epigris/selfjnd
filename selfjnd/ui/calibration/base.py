"""Common parts of the self-calibration windows."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

class CalibrationWindow(QDialog):
    """Window with instructions, a free drawing area and a row of controls.

    Subclasses draw the stimulus in paintEvent and emit `measured` once.
    """

    measured = Signal(float)

    def __init__(self, title, instructions, parent):
        super().__init__(parent, Qt.WindowType.Window)
        self.setWindowTitle(title)
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.instructions = QLabel(instructions)
        self.instructions.setWordWrap(True)
        self.message = QLabel()
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.controls = QHBoxLayout()

        layout = QVBoxLayout(self)
        layout.addWidget(self.instructions)
        layout.addStretch(1)
        layout.addWidget(self.message)
        layout.addLayout(self.controls)

    def add_button(self, text, action, is_default=False):
        button = QPushButton(text)
        button.setAutoDefault(is_default)
        button.setDefault(is_default)
        button.clicked.connect(action)
        self.controls.addWidget(button)
        return button

    def finish(self, value):
        self.measured.emit(value)
        self.accept()
