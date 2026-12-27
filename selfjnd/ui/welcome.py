"""Welcome page (interface.md, "Page d'accueil")."""

import numpy as np
from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget,
)

from selfjnd.model.colorimetry import ColorTransform
from selfjnd.model.ellipse import outline
from selfjnd.model.parameters import COLOR, SCREEN, USER, default_priors, nominal_values
from selfjnd.model.settings import SessionSettings
from selfjnd.stimulus.plate import make_plate
from selfjnd.ui import theme
from selfjnd.ui.pixels import plate_image

ILLUSTRATION_SIZE = 240  # logical pixels
EXAMPLE_PROBE = (213, 148, 81)  # orange, much easier than in a session

TEXT = """
<h3>What SelfJND does</h3>
<p>SelfJND measures which colors you can just tell apart around a reference color. The result
is an ellipse, with its uncertainty: the smaller the ellipse, the finer your discrimination.
You look at plates of dots and tell where a quarter of a ring has a different color.</p>

<h3>Main limitations</h3>
<ul>
<li>SelfJND does its best even if your screen has never been characterized, but the reported
uncertainties are only as good as the parameters you provide. In this first version (v0), only
the ellipse is uncertain: all other parameters are considered exact.</li>
<li><b>Characterization</b> is measuring how the screen turns codes into light.
<b>Calibration</b> is adjusting its output to reach a target. SelfJND uses a characterization to
choose its own colors: do not apply an ICC profile for it.</li>
<li>The light spectrum of the screen is not modeled, so results obtained on different screens
cannot be compared.</li>
</ul>

<h3>Warnings</h3>
<ul>
<li><b>SelfJND is not a medical device</b> and does not replace an examination.</li>
<li><b>Self-calibration procedures involve rapidly changing images and high-contrast patterns.</b> Do not use it if
you are sensitive to them, for instance in case of photosensitive epilepsy.</li>
</ul>

<h3>Before each session</h3>
<ul>
<li>Let the screen warm up for about 30 minutes.</li>
<li>Turn off night mode, True Tone, HDR, adaptive brightness and contrast, and any color
filter or color profile.</li>
<li>Set the brightness once and never change it.</li>
<li>Wear your usual glasses, without tinted or blue-light filtering lenses.</li>
<li>Dim the room and avoid reflections on the screen.</li>
</ul>

<h3>Your data</h3>
<p>All data stay on this computer, in the folder<br><code>{folder}</code></p>
"""

def example_plate_image(size):
    """Plate whose target is on the right, `size` physical pixels wide."""
    priors = {k: v for kind in (SCREEN, COLOR, USER) for k, v in default_priors(kind).items()}
    settings = SessionSettings(root_seed=0)
    transform = ColorTransform(nominal_values(priors), settings)
    plate = make_plate(transform, settings, EXAMPLE_PROBE, "right", 1)
    return plate_image(plate, (size - 2) / plate.total_diameter)

class PlateIllustration(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(ILLUSTRATION_SIZE, ILLUSTRATION_SIZE)
        self._image = None

    def paintEvent(self, event):
        ratio = self.devicePixelRatioF()
        size = round(ILLUSTRATION_SIZE * ratio)
        if self._image is None or self._image.width() != size:
            self._image = example_plate_image(size)
        painter = QPainter(self)
        painter.drawImage(self.rect(), self._image)
        painter.end()

class EllipseIllustration(QWidget):
    """Schematic ellipse: colors inside look like the reference."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(ILLUSTRATION_SIZE, ILLUSTRATION_SIZE)

    def paintEvent(self, event):
        scheme = theme.current()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QPointF(ILLUSTRATION_SIZE / 2, ILLUSTRATION_SIZE / 2)
        for deviation in np.linspace(-0.15, 0.15, 7):
            self._draw_ellipse(painter, center, scheme, deviation)
        painter.setPen(QColor(scheme.text))
        painter.setBrush(QColor(scheme.text))
        painter.drawEllipse(center, 4, 4)
        painter.drawText(center + QPointF(8, 16), "reference")
        painter.drawText(QPointF(8, 20), "different colors")
        painter.end()

    @staticmethod
    def _draw_ellipse(painter, center, scheme, deviation):
        color = QColor(scheme.ellipse)
        is_estimate = abs(deviation) < 1e-9
        color.setAlpha(255 if is_estimate else 70)
        painter.setPen(QPen(color, 2.5 if is_estimate else 1))
        points = 62 * outline((deviation, 0.5 + deviation, 0.6 - deviation))
        painter.drawPolygon(QPolygonF([center + QPointF(x, -y) for x, y in points.tolist()]))

class WelcomePage(QWidget):
    closed = Signal()

    def __init__(self, folder):
        super().__init__()
        text = QTextBrowser()
        text.setHtml(TEXT.format(folder=folder))
        button = QPushButton("Continue")
        button.clicked.connect(self.closed)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h1>Welcome to SelfJND</h1>"))
        layout.addLayout(self._illustrations())
        layout.addWidget(text, 1)
        layout.addWidget(button, 0, Qt.AlignmentFlag.AlignRight)

    @staticmethod
    def _illustrations():
        row = QHBoxLayout()
        row.addStretch(1)
        for widget, caption in (
            (PlateIllustration(), "A plate: here, the ring segment is on the right"),
            (EllipseIllustration(), "The result: an ellipse and its uncertainty"),
        ):
            column = QVBoxLayout()
            column.addWidget(widget, 0, Qt.AlignmentFlag.AlignHCenter)
            column.addWidget(QLabel(caption), 0, Qt.AlignmentFlag.AlignHCenter)
            row.addLayout(column)
            row.addStretch(1)
        return row
