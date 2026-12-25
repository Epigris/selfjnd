"""Gamma of one channel, without hardware (livrable.md, "Mesures et calibration").

Lines alternating between black and the full primary emit, on average, half of
the range of the channel. If a flat patch of code V looks identical, then
(V / 255) ** gamma = 1/2. The black level cancels out in this equation.
"""

import math
import random
import statistics

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QSlider

from selfjnd.model.colorimetry import CHANNELS
from selfjnd.ui.calibration.base import CalibrationWindow
from selfjnd.ui.pixels import draw_centered, striped_image

N_MATCHES = 4
CODE_RANGE = (100, 235)  # gammas from 0.74 to 8.5
LOW_STARTS = (110, 150)
HIGH_STARTS = (205, 235)
STIMULUS_SIZE = (600, 360)  # physical pixels
PATCH_SIZE = 160

INSTRUCTIONS = (
    "The large area alternates black lines and {channel} lines, one physical pixel "
    "high. Step back or blur your eyes until the lines disappear, then move the "
    "slider (← → keys) until the central square has the same brightness as its "
    "surroundings. Confirm with Enter. The match is repeated {n} times.\n\n"
    "This is only valid if one logical pixel is one physical pixel: set the display "
    "scale to 100% and the screen to its native resolution."
)

def gamma_from_code(code):
    """Solve (code / 255) ** gamma = 1/2."""
    return math.log(0.5) / math.log(code / 255)

class GammaWindow(CalibrationWindow):
    def __init__(self, channel, parent=None):
        text = INSTRUCTIONS.format(channel=channel, n=N_MATCHES)
        super().__init__(f"Self-calibration: gamma, {channel}", text, parent)
        self._channel = CHANNELS.index(channel)
        self._codes = []
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(*CODE_RANGE)
        self._slider.setTracking(True)
        self._slider.valueChanged.connect(self.update)
        self.controls.addWidget(self._slider, 1)
        self._match = self.add_button("The square matches", self._confirm, is_default=True)
        self._restart = self.add_button("Start again", self._start)
        self.resize(820, 700)
        self._start()

    def _start(self):
        self._codes = []
        self._match.setText("The square matches")
        self._slider.setEnabled(True)
        self._next_match()

    def _next_match(self):
        """Start alternately from below and from above, to balance the bias."""
        starts = LOW_STARTS if len(self._codes) % 2 == 0 else HIGH_STARTS
        self._slider.setValue(random.randint(*starts))
        self._slider.setFocus()
        self.message.setText(f"Match {len(self._codes) + 1} of {N_MATCHES}")

    def _confirm(self):
        if len(self._codes) == N_MATCHES:
            self.finish(self._result())
            return
        self._codes.append(self._slider.value())
        if len(self._codes) == N_MATCHES:
            self._show_result()
        else:
            self._next_match()

    def _result(self):
        return round(gamma_from_code(statistics.mean(self._codes)), 3)

    def _show_result(self):
        gammas = [gamma_from_code(code) for code in self._codes]
        self.message.setText(
            f"Gamma: {self._result()} (matches from {min(gammas):.2f} to {max(gammas):.2f})"
        )
        self._slider.setValue(round(statistics.mean(self._codes)))
        self._slider.setEnabled(False)
        self._match.setText("Use this value")

    def showEvent(self, event):
        super().showEvent(event)
        self._add_scale_warning()

    def _add_scale_warning(self):
        ratio = self.devicePixelRatioF()
        if ratio != 1:
            self.instructions.setText(
                f"⚠ The display scale is currently {ratio:.0%}, not 100%.\n\n"
                + self.instructions.text()
            )

    def _color(self, code):
        rgb = [0, 0, 0]
        rgb[self._channel] = code
        return rgb

    def paintEvent(self, event):
        image = striped_image(*STIMULUS_SIZE, PATCH_SIZE, self._color(255),
                              self._color(self._slider.value()))
        painter = QPainter(self)
        draw_centered(painter, self, image, center_y=0.56)
        painter.end()
