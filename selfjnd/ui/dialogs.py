"""Small message windows."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

Button = QMessageBox.StandardButton

def _box(icon, title, text, buttons, parent):
    box = QMessageBox(icon, title, text, buttons, parent)
    box.setTextFormat(Qt.TextFormat.PlainText)
    # Block the parent only, so that the main page can still be consulted.
    has_parent = parent is not None
    box.setWindowModality(Qt.WindowModality.WindowModal if has_parent
                          else Qt.WindowModality.NonModal)
    return box

def error_box(title, text, parent=None):
    return _box(QMessageBox.Icon.Warning, title, text, Button.Ok, parent)

def question_box(title, text, on_yes, parent=None):
    """Yes/No question. Closing the window is the same as answering No."""
    box = _box(QMessageBox.Icon.Question, title, text, Button.Yes | Button.No, parent)
    box.setDefaultButton(Button.No)
    box.button(Button.Yes).clicked.connect(on_yes)
    return box
