"""Color spaces and conversions (specification.md, "Espaces colorimétriques").

Colors are arrays whose last axis holds the components.
"""

import numpy as np

from selfjnd.model.parameters import REFERENCE_NAMES

# CIE 1931 XYZ to Judd-Vos XYZ (approximate correction).
M_JUDD_VOS = np.array([
    [1.02701, -0.00017, -0.00009],
    [0.01140, 1.01484, 0.00764],
    [0.00004, 0.00029, 0.99245],
])

# Judd-Vos XYZ to Smith-Pokorny LMS.
M_SMITH_POKORNY = np.array([
    [0.15514, 0.54312, -0.03286],
    [-0.15514, 0.45684, 0.03286],
    [0.0, 0.0, 0.01608],
])

CHANNELS = ("red", "green", "blue")
MIN_PRIMARY_AREA = 1e-3  # below, the three primaries are considered aligned

class InvalidParameters(ValueError):
    """The parameters do not describe a physically possible screen."""

def quantize(rgb):
    """Round to the nearest 8-bit code (operator Q)."""
    return np.clip(np.floor(np.asarray(rgb) + 0.5), 0, 255).astype(int)

def reference_rgb(values):
    return np.array([values[name] for name in REFERENCE_NAMES], dtype=int)

def _xyz_of_unit_luminance(x, y):
    return np.array([x / y, 1.0, (1 - x - y) / y])

def _check_chromaticities(values):
    points = [(values[f"x_{n}"], values[f"y_{n}"]) for n in (*CHANNELS, "white")]
    if any(x < 0 or y <= 0 or x + y > 1 for x, y in points):
        raise InvalidParameters("Each chromaticity needs x ≥ 0, y > 0 and x + y ≤ 1.")
    red, green, blue = (np.array(point) for point in points[:3])
    sides = np.array([green - red, blue - red])
    if abs(np.linalg.det(sides)) / 2 < MIN_PRIMARY_AREA:
        raise InvalidParameters("The three primaries are almost aligned.")

def primaries_matrix(values):
    """Matrix P: XYZ of each primary at full intensity, in columns."""
    _check_chromaticities(values)
    unit = np.column_stack([
        _xyz_of_unit_luminance(values[f"x_{c}"], values[f"y_{c}"]) for c in CHANNELS
    ])
    white = _xyz_of_unit_luminance(values["x_white"], values["y_white"])
    luminances = np.linalg.solve(unit, values["luminance_white"] * white)
    if np.any(luminances <= 0):
        raise InvalidParameters("The white point must be inside the triangle of primaries.")
    return unit * luminances

class ColorTransform:
    """Conversion T between RGB codes and the individual DKL space.

    It depends on one value of every screen, color and user parameter.
    """

    def __init__(self, values, settings):
        self.reference_rgb = reference_rgb(values)
        self.gammas = np.array([values[f"gamma_{c}"] for c in CHANNELS])
        self.k = np.array([settings.k_LM, settings.k_S, settings.k_lum])
        self._black = 1 / values["contrast_white_black"]

        rgb_to_lms = M_SMITH_POKORNY @ M_JUDD_VOS @ primaries_matrix(values)
        light = self._emission(self.linearize(self.reference_rgb))
        reference_lms = rgb_to_lms @ light
        self._check_cones(rgb_to_lms, reference_lms, values["a_isoluminance"])

        self.w = values["a_isoluminance"] * reference_lms[0] / reference_lms[1]
        contrast_to_dkl = self._contrast_to_dkl()
        emission_to_contrast = rgb_to_lms / reference_lms[:, None]
        # G is affine: dkl = matrix @ emission + offset
        self._matrix = contrast_to_dkl @ emission_to_contrast
        self._offset = -contrast_to_dkl @ np.ones(3)
        self._inverse = np.linalg.inv(self._matrix)

    @staticmethod
    def _check_cones(rgb_to_lms, reference_lms, a):
        # If each primary has a positive individual luminance, every code
        # satisfies x_lum > -k_lum, so the projection is always defined.
        luminances = a * rgb_to_lms[0] + rgb_to_lms[1]
        if np.any(luminances <= 0) or np.any(reference_lms <= 0):
            raise InvalidParameters("The primaries give negative cone excitations.")

    def _contrast_to_dkl(self):
        w = self.w
        rows = np.array([[1, -1, 0], [-w, -1, 1 + w], [w, 1, 0]]) / (1 + w)
        return rows * self.k[:, None]

    def _emission(self, linear):
        """Emitted light of each channel, including the black level."""
        return self._black + (1 - self._black) * linear

    def linearize(self, rgb):
        """Gamma correction: codes to linear RGB in [0, 1]."""
        return (np.asarray(rgb) / 255) ** self.gammas

    def encode(self, linear):
        """Linear RGB to unrounded codes. Out-of-range values are clipped."""
        return 255 * np.clip(linear, 0, 1) ** (1 / self.gammas)

    def rgb_to_dkl(self, rgb):
        return self._emission(self.linearize(rgb)) @ self._matrix.T + self._offset

    def dkl_to_linear(self, dkl):
        emission = (np.asarray(dkl) - self._offset) @ self._inverse.T
        return (emission - self._black) / (1 - self._black)

    def chromaticity(self, rgb):
        """Pi o T: position in the MB_ind diagram of the color shown by a code."""
        dkl = self.rgb_to_dkl(rgb)
        return dkl[..., :2] / (1 + dkl[..., 2:] / self.k[2])

    def chromaticity_to_linear(self, chromaticity):
        """Linear RGB of the isoluminant color with this chromaticity."""
        chromaticity = np.asarray(chromaticity)
        zeros = np.zeros(chromaticity.shape[:-1] + (1,))
        return self.dkl_to_linear(np.concatenate([chromaticity, zeros], axis=-1))

    def chromaticity_to_rgb(self, chromaticity):
        """8-bit code of the isoluminant color with this chromaticity."""
        return quantize(self.encode(self.chromaticity_to_linear(chromaticity)))

    def scale_light(self, rgb, factors):
        """8-bit codes of the same color with its light multiplied by factors.

        The black level is part of the light, so the chromaticity is kept.
        """
        factors = np.asarray(factors)[..., None]
        emission = factors * self._emission(self.linearize(rgb))
        return quantize(self.encode((emission - self._black) / (1 - self._black)))

    # Gamut (specification.md, "Bord du gamut le long d'une direction")

    def reference_is_inside(self, margin):
        reference = self.linearize(self.reference_rgb)
        return bool(np.all((reference >= margin) & (reference <= 1 - margin)))

    def max_radii(self, directions, margin):
        """Largest radius inside the gamut for each unit direction."""
        origin = self.chromaticity_to_linear(np.zeros(2))
        slopes = self.chromaticity_to_linear(directions) - origin
        limits = np.where(slopes > 0, 1 - margin, margin)
        with np.errstate(divide="ignore", invalid="ignore"):
            bounds = np.where(slopes == 0, np.inf, (limits - origin) / slopes)
        return np.maximum(bounds.min(axis=-1), 0)

    def isoluminant_gamut(self):
        """Vertices, in MB_ind, of the screen gamut cut by the isoluminant plane."""
        corners = np.array(np.meshgrid([0, 1], [0, 1], [0, 1])).reshape(3, -1).T
        dkl = self._emission(corners) @ self._matrix.T + self._offset
        points = []
        for i in range(8):
            for j in range(i + 1, 8):
                is_edge = np.abs(corners[i] - corners[j]).sum() == 1
                if is_edge and dkl[i, 2] * dkl[j, 2] <= 0 and dkl[i, 2] != dkl[j, 2]:
                    t = dkl[i, 2] / (dkl[i, 2] - dkl[j, 2])
                    points.append((dkl[i] + t * (dkl[j] - dkl[i]))[:2])
        points = np.array(points)
        centered = points - points.mean(axis=0)
        return points[np.argsort(np.arctan2(centered[:, 1], centered[:, 0]))]

    # Copunctal points (specification.md, "Domaine positif et points copunctaux")

    def protan_point(self):
        return np.array([self.k[0] / self.w, -self.k[1]])

    def deutan_point(self):
        return np.array([-self.k[0], -self.k[1]])
