"""Edition of one element ("ModificationP" in interface.md)."""

from dataclasses import dataclass

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea,
    QVBoxLayout, QWidget,
)

from selfjnd.model.colorimetry import InvalidParameters, primaries_matrix
from selfjnd.model.parameters import (
    COLOR, SCREEN, SESSION, SPEC_BY_NAME, USER, specs_of,
)
from selfjnd.storage.names import name_error
from selfjnd.ui.calibration.blind_spot import BlindSpotWindow
from selfjnd.ui.calibration.card import CardWindow
from selfjnd.ui.calibration.gamma import GammaWindow
from selfjnd.ui.calibration.isoluminance import IsoluminanceWindow
from selfjnd.ui.dialogs import error_box, question_box
from selfjnd.ui.formatting import format_exact
from selfjnd.ui.labels import KIND_LABELS

SCREEN_ADVICE = (
    "Best source first: a colorimeter, then the EDID of the screen (on Linux, "
    "“edid-decode” prints the primaries, the white point and the gamma), then the "
    "self-calibrations, then the default values."
)
COLOR_ADVICE = "A mid gray leaves room in every direction."
ADVICE = {SCREEN: SCREEN_ADVICE, COLOR: COLOR_ADVICE}

@dataclass
class Field:
    """One editable parameter."""

    spec: object
    prior: object  # stored prior, whose nominal value is edited
    entry: QLineEdit
    initial_text: str

    def value(self):
        """Typed value. Raises ValueError if it is not a number."""
        return float(self.entry.text().strip().replace(",", "."))

    def is_changed(self):
        return self.entry.text().strip() != self.initial_text

class EditDialog(QDialog):
    changed = Signal(int)

    def __init__(self, database, element):
        super().__init__()  # no parent: the main page must stay accessible
        self._database = database
        self._element = element
        self._fields = {}
        self.setWindowTitle(f"Edit {element.name}")
        self._name = QLineEdit(element.name)
        layout = QVBoxLayout(self)
        layout.addWidget(self._form())
        layout.addLayout(self._buttons())

    # Construction

    def _form(self):
        content = QWidget()
        grid = QGridLayout(content)
        grid.addWidget(QLabel(f"{KIND_LABELS[self._element.kind]} name"), 0, 0)
        grid.addWidget(self._name, 0, 1, 1, 2)
        for spec in specs_of(self._element.kind):
            self._add_field(grid, spec)
        if self._element.kind in ADVICE:
            advice = QLabel(ADVICE[self._element.kind])
            advice.setWordWrap(True)
            grid.addWidget(advice, grid.rowCount(), 0, 1, 6)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        margin = QSize(30, 10)  # room for the scroll bar
        scroll.setMinimumSize((content.sizeHint() + margin)
                              .boundedTo(self.screen().availableSize() * 0.75))
        return scroll

    def _add_field(self, grid, spec):
        prior = self._database.priors(self._element.id)[spec.name]
        text = format_exact(prior.nominal)
        entry = QLineEdit(text)
        entry.setMinimumWidth(110)
        self._fields[spec.name] = Field(spec, prior, entry, text)
        row = grid.rowCount()
        default = self._button(f"Default ({spec.default:g})",
                               lambda: entry.setText(format_exact(spec.default)))
        widgets = [QLabel(spec.label), entry, QLabel(spec.unit), default]
        if spec.calibration:
            widgets.append(self._button("Self-calibrate…", lambda: self._calibrate(spec)))
        for column, widget in enumerate(widgets):
            widget.setEnabled(self._is_editable(spec))
            grid.addWidget(widget, row, column)
        grid.addWidget(QLabel(spec.hint), row, 5)

    @staticmethod
    def _button(text, action):
        button = QPushButton(text)
        button.setAutoDefault(False)
        button.clicked.connect(lambda: action())
        return button

    def _is_editable(self, spec):
        """A reference color is frozen as soon as it has a user profile."""
        has_users = self._database.count_descendants(self._element.id)[USER] > 0
        return spec.owner != COLOR or not has_users

    def _buttons(self):
        confirm = self._button("Confirm", self._confirm)
        confirm.setDefault(True)
        layout = QHBoxLayout()
        layout.addStretch(1)
        layout.addWidget(confirm)
        layout.addWidget(self._button("Cancel", self.reject))
        return layout

    # Self-calibration

    def _calibrate(self, spec):
        window = self._calibration_window(spec)
        entry = self._fields[spec.name].entry
        window.measured.connect(lambda value: entry.setText(format_exact(value)))
        window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        window.show()

    def _calibration_window(self, spec):
        if spec.calibration == "gamma":
            return GammaWindow(spec.name.removeprefix("gamma_"), self)
        if spec.calibration == "resolution":
            return CardWindow(self._valid_value("resolution"), self)
        if spec.calibration == "distance":
            priors = self._database.chain_priors(self._element.id)
            return BlindSpotWindow(priors["resolution"].nominal, self)
        return IsoluminanceWindow(self)

    def _valid_value(self, name):
        """Typed value, or the default one if it is unusable."""
        field = self._fields[name]
        try:
            value = field.value()
        except ValueError:
            return field.spec.default
        return field.spec.default if field.spec.error(value) else value

    # Confirmation

    def _confirm(self):
        errors = self._errors()
        if errors:
            error_box("Impossible modifications", "\n".join(errors), self).open()
        elif self._changes_uncertainties():
            question_box(
                "Uncertainties",
                "These modifications change the uncertainties of the sessions below: "
                "they will have to be computed again.\n\nConfirm the modifications?",
                self._apply, self,
            ).open()
        else:
            self._apply()

    def _errors(self):
        errors = [self._name_error()] + [self._field_error(f) for f in self._fields.values()]
        errors = [error for error in errors if error]
        if not errors and self._element.kind == SCREEN:
            errors = self._screen_errors()
        return errors

    def _name_error(self):
        name = self._name.text()
        if name == self._element.name:
            return None
        others = self._database.used_names() - {self._element.name.lower()}
        return name_error(name, others)

    @staticmethod
    def _field_error(field):
        try:
            return field.spec.error(field.value())
        except ValueError:
            return f"{field.spec.label}: “{field.entry.text()}” is not a number."

    def _screen_errors(self):
        """Constraints between several parameters of the screen."""
        try:
            primaries_matrix({name: f.value() for name, f in self._fields.items()})
        except InvalidParameters as error:
            return [str(error)]
        return []

    def _changes_uncertainties(self):
        has_sessions = self._database.count_descendants(self._element.id)[SESSION] > 0
        return has_sessions and any(
            SPEC_BY_NAME[name].affects_inference for name in self._changed_priors())

    def _changed_priors(self):
        return {
            name: field.prior.with_nominal(field.value())
            for name, field in self._fields.items() if field.is_changed()
        }

    def _apply(self):
        self._database.change(self._element.id, self._name.text(), self._changed_priors(),
                              self._changes_uncertainties())
        self.changed.emit(self._element.id)
        self.accept()
