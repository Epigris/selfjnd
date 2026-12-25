"""Viewing distance, from the position of the blind spot (livrable.md)."""

import math
import random
import statistics

from PySide6.QtCore import QElapsedTimer, QPointF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QPushButton

from selfjnd.ui.calibration.base import CalibrationWindow

BLIND_SPOT_ANGLE = 13.5  # degrees, entry point
N_SWEEPS = 5
SPEED = 2.0  # cm/s
START_OFFSETS = (3.0, 5.0)  # cm from the cross
CROSS_MARGIN = 2.0  # cm from the right edge
DOT_DIAMETER = 0.6  # cm

INSTRUCTIONS = (
    "Sit as you will during the sessions. Close or cover your RIGHT eye and keep "
    "looking at the cross with your LEFT eye, without moving your head.\n"
    "Press Space: a black dot moves to the left. Press Space again as soon as it "
    "disappears from your peripheral vision. Never follow the dot with your eye.\n"
    "This uses the resolution of the screen profile, so measure the resolution first."
)

def distance_from_offset(offset):
    """Viewing distance (cm) from the cross-to-dot distance (cm)."""
    return offset / math.tan(math.radians(BLIND_SPOT_ANGLE))

class BlindSpotWindow(CalibrationWindow):
    def __init__(self, resolution, parent=None):
        super().__init__("Self-calibration: viewing distance", INSTRUCTIONS, parent)
        self._resolution = resolution
        self._offsets = []
        self._start_offset = 0.0
        self._clock = QElapsedTimer()
        self._refresh = QTimer(self, interval=10)
        self._refresh.timeout.connect(self._move)
        self.controls.addStretch(1)
        self._use = self.add_button("Use this value", self._confirm)
        self.add_button("Start again", self._start)
        for button in self.findChildren(QPushButton):
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # Space is for the task
        self.setWindowState(Qt.WindowState.WindowMaximized)
        self._start()

    def _start(self):
        self._refresh.stop()
        self._offsets = []
        self._use.setEnabled(False)
        self.message.setText("Press Space to start.")
        self.update()

    def _offset(self):
        """Current distance between the cross and the dot, in cm."""
        return self._start_offset + SPEED * self._clock.elapsed() / 1000

    def _pixels_per_cm(self):
        """Logical pixels per cm."""
        return self._resolution / self.devicePixelRatioF()

    def keyPressEvent(self, event):
        if event.key() != Qt.Key.Key_Space:
            super().keyPressEvent(event)
        elif not event.isAutoRepeat():
            self._on_space()

    def _on_space(self):
        if self._refresh.isActive():
            self._record()
        elif len(self._offsets) < N_SWEEPS:
            self._begin_sweep()

    def _begin_sweep(self):
        # A random start prevents the user from counting the time.
        self._start_offset = random.uniform(*START_OFFSETS)
        self._clock.start()
        self._refresh.start()
        self.message.setText(f"Sweep {len(self._offsets) + 1} of {N_SWEEPS}")

    def _move(self):
        if self._offset() * self._pixels_per_cm() > self._cross().x():
            self._refresh.stop()
            self.message.setText(
                "The dot reached the edge of the window. Press Space to try again; "
                "if the dot never disappears, move closer to the screen."
            )
        self.update()

    def _record(self):
        self._offsets.append(self._offset())
        self._refresh.stop()
        if len(self._offsets) < N_SWEEPS:
            self.message.setText(f"{len(self._offsets)} of {N_SWEEPS} done. "
                                 "Press Space for the next one.")
        else:
            self._show_result()
        self.update()

    def _result(self):
        return round(distance_from_offset(statistics.mean(self._offsets)), 1)

    def _show_result(self):
        distances = [distance_from_offset(offset) for offset in self._offsets]
        self.message.setText(
            f"Viewing distance: {self._result()} cm "
            f"(sweeps from {min(distances):.0f} to {max(distances):.0f} cm)"
        )
        self._use.setEnabled(True)

    def _confirm(self):
        self.finish(self._result())

    def _cross(self):
        x = self.width() - CROSS_MARGIN * self._pixels_per_cm()
        return QPointF(x, self.height() / 2)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        cross, arm = self._cross(), 0.3 * self._pixels_per_cm()
        painter.setPen(QPen(QColor("white"), 3))
        painter.drawLine(cross - QPointF(arm, 0), cross + QPointF(arm, 0))
        painter.drawLine(cross - QPointF(0, arm), cross + QPointF(0, arm))
        if self._refresh.isActive():
            radius = DOT_DIAMETER / 2 * self._pixels_per_cm()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("black"))
            offset = QPointF(self._offset() * self._pixels_per_cm(), 0)
            painter.drawEllipse(cross - offset, radius, radius)
        painter.end()
