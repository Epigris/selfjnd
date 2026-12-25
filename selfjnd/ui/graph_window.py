"""Graph of a session in the MB_ind diagram (interface.md, "Représentation graphique")."""

import math
from dataclasses import dataclass

import numpy as np
from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget,
)

from selfjnd.model.colorimetry import ColorTransform
from selfjnd.model.ellipse import outline
from selfjnd.model.parameters import nominal_values
from selfjnd.model.settings import ELLIPSE_NAMES
from selfjnd.ui import theme
from selfjnd.ui.labels import STATE_LABELS

SAMPLE_ALPHA = 40  # opacity of the sampled objects, out of 255
SCALE_RANGE = (10.0, 1e6)  # pixels per unit
DASH = Qt.PenStyle.DashLine
DOT = Qt.PenStyle.DotLine
DASH_DOT = Qt.PenStyle.DashDotLine
SOLID = Qt.PenStyle.SolidLine

@dataclass
class GraphData:
    """Everything to draw, in MB_ind coordinates."""

    ellipse: np.ndarray
    sampled_ellipses: list
    gamut: np.ndarray
    sampled_gamuts: list
    protan: np.ndarray
    sampled_protans: np.ndarray
    deutan: np.ndarray
    probes: np.ndarray  # answered trials
    correct: np.ndarray

def load_graph_data(database, session_id):
    """Last computed uncertainties, with the current nominal parameters."""
    settings = database.session_settings(session_id)
    posterior = database.posterior(session_id)
    nominal = ColorTransform(nominal_values(database.chain_priors(session_id)), settings)
    transforms = [ColorTransform(draw["eta"], settings) for draw in posterior.sample]
    answers = database.answers(session_id)
    estimate = [posterior.summary[name]["mean"] for name in ELLIPSE_NAMES]
    return GraphData(
        ellipse=outline(estimate),
        sampled_ellipses=[outline(draw["phi"], 91) for draw in posterior.sample],
        gamut=nominal.isoluminant_gamut(),
        sampled_gamuts=[transform.isoluminant_gamut() for transform in transforms],
        protan=nominal.protan_point(),
        sampled_protans=np.array([transform.protan_point() for transform in transforms]),
        deutan=nominal.deutan_point(),
        probes=nominal.chromaticity(answers.rgb),
        correct=answers.correct,
    )

def tick_step(span):
    """Step 1, 2 or 5 times a power of ten, giving 4 to 10 ticks over a span."""
    power = 10 ** math.floor(math.log10(span / 4))
    return max(step * power for step in (1, 2, 5) if step * power <= span / 4)

class GraphView(QWidget):
    """Plot with one common scale for both axes. Wheel to zoom, drag to move."""

    def __init__(self, data):
        super().__init__()
        self._data = data
        self._center = np.zeros(2)
        self._scale = 1.0  # logical pixels per unit
        self._dragged_from = None
        self._must_fit = True
        self.setMinimumSize(560, 460)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    # View

    def fit(self, points):
        low, high = points.min(axis=0), points.max(axis=0)
        width, height = np.maximum(high - low, 1e-9)
        self._center = (low + high) / 2
        self._scale = 0.8 * min(self.width() / width, self.height() / height)
        self.update()

    def stop_automatic_fit(self):
        """Keep the view chosen by the user when the window is resized."""
        self._must_fit = False

    def fit_ellipse(self):
        self.fit(np.vstack([self._data.ellipse * 1.5, self._data.probes]))

    def fit_gamut(self):
        self.fit(self._data.gamut)

    def fit_all(self):
        self.fit(np.vstack([self._data.gamut, self._data.protan, self._data.deutan]))

    def zoom(self, factor, anchor=None):
        """Change the scale, keeping the point under the anchor in place."""
        anchor = anchor or QPointF(self.width() / 2, self.height() / 2)
        fixed = self._to_data(anchor)
        self._scale = min(max(self._scale * factor, SCALE_RANGE[0]), SCALE_RANGE[1])
        self._center += fixed - self._to_data(anchor)
        self.update()

    def _to_screen(self, point):
        x, y = (np.asarray(point) - self._center) * self._scale
        return QPointF(self.width() / 2 + x, self.height() / 2 - y)

    def _to_data(self, position):
        x = position.x() - self.width() / 2
        y = self.height() / 2 - position.y()
        return self._center + np.array([x, y]) / self._scale

    def resizeEvent(self, event):
        if self._must_fit:  # until the user moves or zooms
            self.fit_ellipse()

    def wheelEvent(self, event):
        self.stop_automatic_fit()
        self.zoom(1.0015 ** event.angleDelta().y(), event.position())

    def mousePressEvent(self, event):
        self._dragged_from = event.position()

    def mouseMoveEvent(self, event):
        self.stop_automatic_fit()
        shift = self._to_data(self._dragged_from) - self._to_data(event.position())
        self._center = self._center + shift
        self._dragged_from = event.position()
        self.update()

    # Drawing

    def paintEvent(self, event):
        scheme = theme.current()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(scheme.window))
        self._draw_axes(painter, scheme)
        self._draw_samples(painter, scheme)
        self._draw_confusion_lines(painter, scheme)
        self._draw_polygon(painter, self._data.gamut, scheme.gamut)
        self._draw_polygon(painter, self._data.ellipse, scheme.ellipse, width=2.5)
        self._draw_probes(painter, scheme)
        painter.end()

    @staticmethod
    def _pen(color, width=1.5, style=SOLID, alpha=255):
        color = QColor(color)
        color.setAlpha(alpha)
        return QPen(color, width, style)

    def _draw_polygon(self, painter, points, color, width=1.5, alpha=255):
        painter.setPen(self._pen(color, width, alpha=alpha))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(QPolygonF([self._to_screen(point) for point in points]))

    def _draw_samples(self, painter, scheme):
        for gamut in self._data.sampled_gamuts:
            self._draw_polygon(painter, gamut, scheme.gamut, 1, SAMPLE_ALPHA)
        for ellipse in self._data.sampled_ellipses:
            self._draw_polygon(painter, ellipse, scheme.ellipse, 1, SAMPLE_ALPHA)
        for point in self._data.sampled_protans:
            self._draw_copunctal(painter, point, scheme.protan, DASH, "", SAMPLE_ALPHA)

    def _draw_confusion_lines(self, painter, scheme):
        self._draw_copunctal(painter, self._data.protan, scheme.protan, DASH, "protan")
        self._draw_copunctal(painter, self._data.deutan, scheme.deutan, DASH_DOT, "deutan")
        # The tritan copunctal point is at infinity, towards positive S.
        origin = self._to_screen((0, 0))
        painter.setPen(self._pen(scheme.tritan, style=DOT, width=2.5))
        painter.drawLine(origin, QPointF(origin.x(), min(origin.y(), 0)))

    def _draw_copunctal(self, painter, point, color, style, name, alpha=255):
        position = self._to_screen(point)
        painter.setPen(self._pen(color, style=style, width=2, alpha=alpha))
        painter.drawLine(self._to_screen((0, 0)), position)
        painter.setBrush(painter.pen().color())
        painter.drawEllipse(position, 4, 4)
        self._draw_beside(painter, position, 8, -6, name)

    def _draw_beside(self, painter, position, gap, shift, text):
        """Text on the right of a point, or on its left if it would be cut."""
        x, width = position.x() + gap, painter.fontMetrics().horizontalAdvance(text)
        if position.x() <= self.width() < x + width:
            x = position.x() - gap - width
        painter.drawText(QPointF(x, position.y() + shift), text)

    def _draw_probes(self, painter, scheme):
        """Correct answers are filled disks, incorrect answers are crosses."""
        for probe, is_correct in zip(self._data.probes, self._data.correct):
            position = self._to_screen(probe)
            if is_correct:
                draw_correct_mark(painter, position, scheme)
            else:
                draw_incorrect_mark(painter, position, scheme)

    def _draw_axes(self, painter, scheme):
        painter.setPen(self._pen(scheme.text, 1))
        metrics = painter.fontMetrics()
        step = tick_step(self.width() / self._scale)
        low, high = self._to_data(QPointF(0, self.height())), self._to_data(
            QPointF(self.width(), 0))
        bottom, left = self.height() - 6, 6
        for k in range(math.ceil(low[0] / step), math.floor(high[0] / step) + 1):
            x = self._to_screen((k * step, 0)).x()
            painter.drawLine(QPointF(x, bottom), QPointF(x, bottom + 6))
            text = f"{k * step:.6g}"
            if x + 3 + metrics.horizontalAdvance(text) <= self.width():  # else it is cut
                painter.drawText(QPointF(x + 3, bottom), text)
        for k in range(math.ceil(low[1] / step), math.floor(high[1] / step) + 1):
            y = self._to_screen((0, k * step)).y()
            painter.drawLine(QPointF(0, y), QPointF(left, y))
            painter.drawText(QPointF(left + 3, y + 4), f"{k * step:.6g}")
        painter.setPen(self._pen(scheme.text, 1))
        above_ticks = -metrics.height() - 8
        painter.drawText(QRectF(self.rect()).adjusted(0, 0, -8, above_ticks),
                         Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight,
                         "x'(L−M)")
        painter.drawText(QPointF(60, max(18, metrics.ascent() + 2)), "x'(S)")

def draw_correct_mark(painter, position, scheme):
    painter.setPen(QPen(QColor(scheme.ellipse), 1))
    painter.setBrush(QColor(scheme.base))
    painter.drawEllipse(position, 4, 4)

def draw_incorrect_mark(painter, position, scheme):
    painter.setPen(QPen(QColor(scheme.ellipse), 2))
    for sign in (1, -1):
        painter.drawLine(position + QPointF(-4, -4 * sign), position + QPointF(4, 4 * sign))

class Legend(QWidget):
    ROWS = (
        ("Estimated ellipse", "ellipse", SOLID), ("Screen gamut", "gamut", SOLID),
        ("Protan line", "protan", DASH), ("Deutan line", "deutan", DASH_DOT),
        ("Tritan line", "tritan", DOT),
        ("Correct answer", "correct", None), ("Incorrect answer", "incorrect", None),
    )
    TEXT_LEFT = 48  # room for the symbols

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def _row_height(self):
        return max(24, self.fontMetrics().height() + 6)

    def sizeHint(self):
        """The size follows the font, which depends on the system."""
        metrics = self.fontMetrics()
        text_width = max(metrics.horizontalAdvance(text) for text, _, _ in self.ROWS)
        return QSize(self.TEXT_LEFT + text_width + 8,
                     self._row_height() * len(self.ROWS) + 8)

    def paintEvent(self, event):
        scheme = theme.current()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        row_height = self._row_height()
        for i, (text, name, style) in enumerate(self.ROWS):
            y = row_height * (i + 0.5) + 4
            self._draw_symbol(painter, y, name, style, scheme)
            painter.setPen(QColor(scheme.text))
            row = QRectF(self.TEXT_LEFT, y - row_height / 2,
                         self.width() - self.TEXT_LEFT, row_height)
            painter.drawText(row, Qt.AlignmentFlag.AlignVCenter, text)
        painter.end()

    @staticmethod
    def _draw_symbol(painter, y, name, style, scheme):
        if name == "correct":
            draw_correct_mark(painter, QPointF(22, y), scheme)
        elif name == "incorrect":
            draw_incorrect_mark(painter, QPointF(22, y), scheme)
        else:
            painter.setPen(QPen(QColor(getattr(scheme, name)), 2.5, style))
            painter.drawLine(QPointF(4, y), QPointF(40, y))

class GraphWindow(QDialog):
    def __init__(self, database, session_id):
        super().__init__(None, Qt.WindowType.Window)  # keeps the main page accessible
        self.setWindowTitle(f"Graph of {database.element(session_id).name}")
        self._view = GraphView(load_graph_data(database, session_id))
        state = STATE_LABELS[database.is_propagated(session_id)]
        n_trials = database.posterior(session_id).n_trials
        help_label = QLabel(
            f"State: {state}. The ellipses use {n_trials} trials.\n"
            "Transparent objects are drawn from the uncertainties.\n"
            "Wheel or + − to zoom, drag to move.")
        help_label.setWordWrap(True)
        layout = QHBoxLayout(self)
        layout.addWidget(self._view, 1)
        layout.addLayout(self._side_column(help_label))
        self.resize(980, 640)

    def _side_column(self, help_label):
        view = self._view
        column = QVBoxLayout()
        legend = Legend()
        column.addWidget(legend)
        width = max(190, legend.sizeHint().width())
        actions = (
            ("Fit the ellipse", view.fit_ellipse), ("Fit the gamut", view.fit_gamut),
            ("Fit everything", view.fit_all),
            ("Zoom in (+)", lambda: view.zoom(1.5)), ("Zoom out (−)", lambda: view.zoom(1 / 1.5)),
        )
        for text, action in actions:
            button = QPushButton(text)
            button.setAutoDefault(False)
            button.clicked.connect(lambda _=False, a=action: self._change_view(a))
            column.addWidget(button)
            width = max(width, button.sizeHint().width())
        column.addStretch(1)
        help_label.setFixedWidth(width)
        help_label.setMinimumHeight(help_label.heightForWidth(width))
        column.addWidget(help_label)
        return column

    def _change_view(self, action):
        self._view.stop_automatic_fit()
        action()

    def keyPressEvent(self, event):
        factors = {Qt.Key.Key_Plus: 1.5, Qt.Key.Key_Minus: 1 / 1.5}
        if event.key() in factors:
            self._change_view(lambda: self._view.zoom(factors[event.key()]))
        else:
            super().keyPressEvent(event)
