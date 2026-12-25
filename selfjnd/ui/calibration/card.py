"""Screen resolution, by comparison with a bank card (livrable.md)."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QSlider

from selfjnd.ui import theme
from selfjnd.ui.calibration.base import CalibrationWindow

# ISO/IEC 7810 ID-1 format, in cm.
CARD_WIDTH = 8.560
CARD_HEIGHT = 5.398
CARD_CORNER = 0.318

RESOLUTION_RANGE = (20, 250)  # physical pixels per cm

INSTRUCTIONS = (
    "Hold a bank card (or any card of the same format) flat against the screen, over "
    "the rectangle. Move the slider until both have exactly the same width; the ← → "
    "keys change it by one physical pixel. Look straight at each edge with one eye "
    "closed, and do not press on the screen."
)

class CardWindow(CalibrationWindow):
    def __init__(self, current_resolution, parent=None):
        super().__init__("Self-calibration: screen resolution", INSTRUCTIONS, parent)
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(*(round(r * CARD_WIDTH) for r in RESOLUTION_RANGE))
        self._slider.setPageStep(20)
        self._slider.setValue(round(current_resolution * CARD_WIDTH))
        self._slider.valueChanged.connect(self._show_value)
        self.controls.addWidget(self._slider, 1)
        self.add_button("Use this value", self._confirm, is_default=True)
        self.resize(1000, 720)
        self._show_value()
        self._slider.setFocus()

    def _resolution(self):
        return round(self._slider.value() / CARD_WIDTH, 2)

    def _show_value(self):
        self.message.setText(f"{self._resolution():.2f} physical pixels per cm")
        self.update()

    def _confirm(self):
        self.finish(self._resolution())

    def paintEvent(self, event):
        scheme = theme.current()
        scale = self._slider.value() / CARD_WIDTH / self.devicePixelRatioF()
        width, height = CARD_WIDTH * scale, CARD_HEIGHT * scale
        card = QRectF((self.width() - width) / 2, (self.height() - height) / 2, width, height)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(Qt.PenStyle.NoPen))
        painter.setBrush(QColor(scheme.highlight))
        painter.drawRoundedRect(card, CARD_CORNER * scale, CARD_CORNER * scale)
        painter.end()
