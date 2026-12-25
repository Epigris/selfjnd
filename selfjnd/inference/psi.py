"""Adaptive choice of the probes (specification.md, "Procédure Psi")."""

from dataclasses import dataclass

import numpy as np

from selfjnd.inference.particles import systematic_resampling
from selfjnd.model import ellipse
from selfjnd.model.psychometric import probability_correct
from selfjnd.model.seeds import stream

MAX_ENLARGEMENTS = 20

class NoProbeAvailable(RuntimeError):
    """No displayable color differs from the reference color."""

@dataclass(frozen=True)
class Candidates:
    """Distinct displayable probes, in lexicographic order of their codes."""

    demanded: np.ndarray  # x'^dem, shape (c, 2)
    rgb: np.ndarray  # V, shape (c, 3)
    displayed: np.ndarray  # x', shape (c, 2)
    theta: np.ndarray
    kappa: np.ndarray
    truncated: np.ndarray

    def __len__(self):
        return len(self.kappa)

@dataclass(frozen=True)
class Probe:
    """Chosen probe and its log ("Journal de la procédure Psi")."""

    demanded: tuple
    rgb: tuple
    displayed: tuple
    theta: float
    kappa: float
    truncated: bool
    is_random: bool
    information: float
    predicted_correct: float
    max_information: float
    n_candidates: int

def binary_entropy(p):
    """Entropy of a binary answer, in bits. p is never 0 nor 1 here."""
    return -p * np.log2(p) - (1 - p) * np.log2(1 - p)

class PsiProcedure:
    def __init__(self, transform, values, settings):
        """transform and values are the nominal ones (eta hat)."""
        self.transform = transform
        self.settings = settings
        self.slope = values["slope"]
        self.lapse_rate = values["lapse_rate"]
        n = settings.psi_n_directions
        self._theta = 2 * np.pi * np.arange(n) / n
        self._directions = np.column_stack([np.cos(self._theta), np.sin(self._theta)])
        self._max_radii = transform.max_radii(self._directions, settings.psi_gamut_margin)
        self._factors = np.geomspace(
            settings.psi_radius_factor_min, settings.psi_radius_factor_max,
            settings.psi_n_radii,
        )

    def choose(self, phi, weights, n):
        """Choose the probe of trial n from the online particles."""
        candidates = self._candidates((weights[:, None] * phi).sum(axis=0))
        phi, weights = self._subsample(phi, weights, n)
        information, predicted = self._information(candidates.displayed, phi, weights)
        rng = stream(self.settings.root_seed, "psi_choice", n)
        is_random = (rng.random() < self.settings.psi_random_probe_rate
                     or n <= self.settings.psi_n_initial_random)
        if is_random:
            eligible = np.arange(len(candidates))
        else:
            eligible = np.flatnonzero(information == information.max())
        chosen = eligible[rng.integers(len(eligible))]
        return self._describe(candidates, chosen, is_random, information, predicted)

    # Construction of the candidates

    def _candidates(self, mean_phi):
        """Displayable probes around the estimated ellipse.

        If the ellipse is so small that every candidate is rounded to the
        reference color, the radii are doubled until one becomes visible.
        """
        factors = self._factors
        for _ in range(MAX_ENLARGEMENTS):
            candidates = self._candidates_with(mean_phi, factors)
            if len(candidates):
                return candidates
            factors = 2 * factors
        raise NoProbeAvailable(
            "No displayable color differs from the reference color inside the gamut."
        )

    def _candidates_with(self, mean_phi, factors):
        x, y = self._directions.T
        estimated = 1 / np.sqrt(ellipse.squared_distance(ellipse.precision(mean_phi), x, y))
        # Rows are sorted by factor then direction, which is the merging priority.
        wanted = factors[:, None] * estimated
        radii = np.minimum(wanted, self._max_radii)
        demanded = (radii[..., None] * self._directions).reshape(-1, 2)
        rgb = self.transform.chromaticity_to_rgb(demanded)
        kept = self._distinct_codes(rgb)
        n_directions = len(self._theta)
        return Candidates(
            demanded=demanded[kept],
            rgb=rgb[kept],
            displayed=self.transform.chromaticity(rgb[kept]),
            theta=self._theta[kept % n_directions],
            kappa=factors[kept // n_directions],
            truncated=(wanted > self._max_radii).ravel()[kept],
        )

    def _distinct_codes(self, rgb):
        """First row of each code, sorted by code, without the reference."""
        codes, first_rows = np.unique(rgb, axis=0, return_index=True)
        is_reference = np.all(codes == self.transform.reference_rgb, axis=1)
        return first_rows[~is_reference]

    # Informative value

    def _subsample(self, phi, weights, n):
        size = self.settings.psi_n_particles
        if size >= len(phi):
            return phi, weights
        rng = stream(self.settings.root_seed, "psi_particles", n)
        chosen = systematic_resampling(weights, size, rng.random())
        return phi[chosen], np.full(size, 1 / size)

    def _information(self, displayed, phi, weights):
        """Mutual information between the answer and phi, for each candidate."""
        matrices = [c[:, None] for c in ellipse.precision(phi)]
        d2 = ellipse.squared_distance(matrices, displayed[:, 0], displayed[:, 1])
        p = probability_correct(d2, self.slope, self.lapse_rate)
        predicted = weights @ p
        return binary_entropy(predicted) - weights @ binary_entropy(p), predicted

    @staticmethod
    def _describe(candidates, chosen, is_random, information, predicted):
        return Probe(
            demanded=tuple(candidates.demanded[chosen].tolist()),
            rgb=tuple(candidates.rgb[chosen].tolist()),
            displayed=tuple(candidates.displayed[chosen].tolist()),
            theta=float(candidates.theta[chosen]),
            kappa=float(candidates.kappa[chosen]),
            truncated=bool(candidates.truncated[chosen]),
            is_random=bool(is_random),
            information=float(information[chosen]),
            predicted_correct=float(predicted[chosen]),
            max_information=float(information.max()),
            n_candidates=len(candidates),
        )
