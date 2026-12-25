"""Color schemes (livrable.md, "Logiciel final").

The default background is a medium gray. Elements differ by lightness or on the
blue-yellow axis, and never by hue alone, so that dichromats can tell them apart.
"""

from dataclasses import dataclass

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

@dataclass(frozen=True)
class Scheme:
    window: str
    base: str  # background of lists and fields
    text: str
    disabled_text: str
    button: str
    highlight: str
    highlight_text: str
    # Graph
    ellipse: str
    gamut: str
    protan: str
    deutan: str
    tritan: str

SCHEMES = {
    "Medium gray": Scheme(
        window="#808080", base="#9c9c9c", text="#000000", disabled_text="#5c5c5c",
        button="#b0b0b0", highlight="#00305c", highlight_text="#ffffff",
        ellipse="#000000", gamut="#ffffff",
        protan="#ffe94a", deutan="#00265e", tritan="#a8dcff",
    ),
    "Dark": Scheme(
        window="#2b2b2b", base="#1c1c1c", text="#f2f2f2", disabled_text="#8a8a8a",
        button="#444444", highlight="#f0c808", highlight_text="#000000",
        ellipse="#ffffff", gamut="#b0b0b0",
        protan="#f0e442", deutan="#4a90e2", tritan="#b5e1ff",
    ),
    "Light": Scheme(
        window="#e6e6e6", base="#ffffff", text="#000000", disabled_text="#7a7a7a",
        button="#d4d4d4", highlight="#00477a", highlight_text="#ffffff",
        ellipse="#000000", gamut="#5a5a5a",
        protan="#a87800", deutan="#00265e", tritan="#3f9fdd",
    ),
}
DEFAULT = "Medium gray"

_current_name = DEFAULT

def current_name():
    return _current_name

def current():
    return SCHEMES[_current_name]

def _palette(scheme):
    role = QPalette.ColorRole
    colors = {
        role.Window: scheme.window, role.WindowText: scheme.text,
        role.Base: scheme.base, role.AlternateBase: scheme.window,
        role.Text: scheme.text, role.PlaceholderText: scheme.disabled_text,
        role.Button: scheme.button, role.ButtonText: scheme.text,
        role.ToolTipBase: scheme.base, role.ToolTipText: scheme.text,
        role.Highlight: scheme.highlight, role.HighlightedText: scheme.highlight_text,
        role.Link: scheme.text,
    }
    palette = QPalette(QColor(scheme.button), QColor(scheme.window))
    for color_role, color in colors.items():
        palette.setColor(color_role, QColor(color))
    for color_role in (role.WindowText, role.Text, role.ButtonText):
        palette.setColor(QPalette.ColorGroup.Disabled, color_role,
                         QColor(scheme.disabled_text))
    return palette

def apply(name):
    """Switch the whole application, open windows included."""
    global _current_name
    _current_name = name if name in SCHEMES else DEFAULT
    QApplication.instance().setPalette(_palette(current()))
