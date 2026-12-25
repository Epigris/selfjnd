"""Drawing of the dependency chain (livrable.md, "Chaîne de dépendance")."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from selfjnd.model.parameters import KINDS
from selfjnd.ui import theme
from selfjnd.ui.labels import KIND_LABELS

EXPLANATION = (
    "Each element depends on everything before it in the chain. Two results can only be "
    "compared rigorously if everything before them is the same: for instance, two sessions "
    "of the same user profile, or two user profiles under the same reference color."
)
ARROW = 44
HEIGHT = 40

class ChainWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._current_kind = None
        self.setFixedHeight(HEIGHT + 4)
        self.setMinimumWidth(620)

    def set_current_kind(self, kind):
        """Highlight the level of the selected element."""
        self._current_kind = kind
        self.update()

    def paintEvent(self, event):
        scheme = theme.current()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        width = min(200, (self.width() - 4 - ARROW * (len(KINDS) - 1)) / len(KINDS))
        for i, kind in enumerate(KINDS):
            box = QRectF(2 + i * (width + ARROW), 2, width, HEIGHT)
            self._draw_box(painter, scheme, box, kind)
            if kind != KINDS[-1]:
                self._draw_arrow(painter, scheme, box.right(), box.center().y())
        painter.end()

    def _draw_box(self, painter, scheme, box, kind):
        is_current = kind == self._current_kind
        painter.setPen(QPen(QColor(scheme.text), 1))
        painter.setBrush(QColor(scheme.highlight if is_current else scheme.base))
        painter.drawRoundedRect(box, 6, 6)
        painter.setPen(QColor(scheme.highlight_text if is_current else scheme.text))
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, KIND_LABELS[kind])

    @staticmethod
    def _draw_arrow(painter, scheme, x, y):
        painter.setPen(QPen(QColor(scheme.text), 2))
        tip = QPointF(x + ARROW - 6, y)
        painter.drawLine(QPointF(x + 6, y), tip)
        painter.drawLine(tip, tip + QPointF(-7, -5))
        painter.drawLine(tip, tip + QPointF(-7, 5))
