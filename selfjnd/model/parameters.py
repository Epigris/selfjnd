"""List of the uncertain parameters (parametres_notations.md).

Level A: inferred from the answers (the ellipse, see settings.py).
Level B: drawn from a prior, never updated by the answers.
Level C: fixed value without uncertainty.
"""

import math
from dataclasses import dataclass

from selfjnd.model.priors import Dirac, prior_from_dict, prior_to_dict

SCREEN = "screen"
COLOR = "color"
USER = "user"
SESSION = "session"

# Dependency chain (livrable.md, "Chaîne de dépendance").
KINDS = (SCREEN, COLOR, USER, SESSION)

@dataclass(frozen=True)
class ParameterSpec:
    name: str
    label: str
    owner: str
    level: str
    default: float
    hint: str
    unit: str = ""
    lower: float = -math.inf  # exclusive, except for integers
    upper: float = math.inf  # exclusive, except for integers
    is_integer: bool = False
    # False when the value never enters the likelihood (limites_connues.md).
    affects_inference: bool = True
    calibration: str | None = None

    def error(self, value):
        """Return why the value is outside the domain, or None."""
        if not math.isfinite(value):
            return f"{self.label}: the value must be a finite number."
        if self.is_integer:
            valid = value == int(value) and self.lower <= value <= self.upper
            kind = f"an integer between {self.lower:g} and {self.upper:g}"
        else:
            valid = self.lower < value < self.upper
            kind = self._interval_text()
        return None if valid else f"{self.label}: the value must be {kind}."

    def _interval_text(self):
        if math.isinf(self.upper):
            return f"strictly greater than {self.lower:g}"
        return f"strictly between {self.lower:g} and {self.upper:g}"

def _chromaticity(name, label, default):
    hint = "CIE 1931 xy. Often listed in the EDID of the screen."
    return ParameterSpec(name, label, SCREEN, "B", default, hint, lower=0, upper=1)

def _gamma(channel):
    return ParameterSpec(
        f"gamma_{channel}", f"Gamma, {channel}", SCREEN, "B", 2.2,
        "Usually between 1.8 and 2.6.", lower=0, calibration="gamma",
    )

def _reference(channel):
    return ParameterSpec(
        f"value_{channel}_reference", f"{channel.capitalize()} code", COLOR, "C", 186,
        "Integer code. A mid gray leaves room in every direction.",
        lower=0, upper=255, is_integer=True,
    )

SPECS = (
    _chromaticity("x_red", "Red primary, x", 0.64),
    _chromaticity("y_red", "Red primary, y", 0.33),
    _chromaticity("x_green", "Green primary, x", 0.30),
    _chromaticity("y_green", "Green primary, y", 0.60),
    _chromaticity("x_blue", "Blue primary, x", 0.15),
    _chromaticity("y_blue", "Blue primary, y", 0.06),
    _chromaticity("x_white", "White point, x", 0.3127),
    _chromaticity("y_white", "White point, y", 0.3290),
    _gamma("red"),
    _gamma("green"),
    _gamma("blue"),
    ParameterSpec(
        "luminance_white", "White luminance", SCREEN, "B", 200,
        "Usually between 80 and 400.", "cd/m²", lower=0, affects_inference=False,
    ),
    ParameterSpec(
        "contrast_white_black", "White/black contrast", SCREEN, "B", 1000,
        "About 1000 for IPS, 3000 for VA, much higher for OLED.", lower=1,
    ),
    ParameterSpec(
        "resolution", "Resolution", SCREEN, "C", 56,
        "Physical pixels per cm. About 36 for 24-inch Full HD, 56 for 15.6-inch Full HD.",
        "px/cm", lower=0, affects_inference=False, calibration="resolution",
    ),
    _reference("red"),
    _reference("green"),
    _reference("blue"),
    ParameterSpec(
        "a_isoluminance", "Isoluminance parameter a", USER, "B", 1,
        "Relative weight of L cones in individual luminance. Keep 1 if unknown.",
        lower=0, calibration="isoluminance",
    ),
    ParameterSpec(
        "distance", "Viewing distance", USER, "C", 57,
        "Usually between 40 and 80.", "cm", lower=0,
        affects_inference=False, calibration="distance",
    ),
    ParameterSpec(
        "lapse_rate", "Lapse rate", USER, "B", 0.02,
        "Share of answers given at random by inattention. Usually 0 to 0.05.",
        lower=0, upper=0.75,
    ),
    ParameterSpec(
        "slope", "Psychometric slope", USER, "B", 2,
        "Usually between 1 and 4.", lower=0,
    ),
)

SPEC_BY_NAME = {spec.name: spec for spec in SPECS}
REFERENCE_NAMES = tuple(spec.name for spec in SPECS if spec.owner == COLOR)

def specs_of(kind):
    return [spec for spec in SPECS if spec.owner == kind]

def default_priors(kind):
    """Default prior of each parameter owned by a kind of element."""
    return {spec.name: Dirac(spec.default) for spec in specs_of(kind)}

def nominal_values(priors):
    """The nominal value (eta hat) of each parameter."""
    return {name: prior.nominal for name, prior in priors.items()}

def priors_to_dict(priors):
    return {name: prior_to_dict(prior) for name, prior in priors.items()}

def priors_from_dict(data):
    return {name: prior_from_dict(prior) for name, prior in data.items()}
