"""Individual isoluminance: placeholder, the measurement is not part of v0."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QDialog

class IsoluminanceWindow(QDialog):
    """Empty window. The minimum motion method (livrable.md) will go here."""

    measured = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Self-calibration: isoluminance (not available in v0)")
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.resize(640, 400)
