"""Computations of a running session, without storage nor interface.

It is the online mode of specification.md: one draw eta, equal to the nominal
values. The online state is never stored: it is rebuilt from the answers
when a session is continued (interface.md, "DonnéesP").
"""

from dataclasses import dataclass

import numpy as np

from selfjnd.inference.particles import ParticleBlock
from selfjnd.inference.psi import Probe, PsiProcedure
from selfjnd.model.colorimetry import ColorTransform
from selfjnd.model.parameters import nominal_values
from selfjnd.model.seeds import stream
from selfjnd.stimulus.plate import Plate, draw_quadrant, make_plate

class SessionRefused(ValueError):
    """The session cannot start with these parameters."""

@dataclass(frozen=True)
class PreparedTrial:
    n: int
    probe: Probe
    quadrant: str
    plate: Plate

class SessionEngine:
    def __init__(self, priors, settings):
        self.settings = settings
        self.values = nominal_values(priors)
        self.transform = ColorTransform(self.values, settings)
        self._check_reference()
        self._psi = PsiProcedure(self.transform, self.values, settings)
        self._particles = None

    def _check_reference(self):
        margin = self.settings.psi_gamut_margin
        if not self.transform.reference_is_inside(margin):
            raise SessionRefused(
                "The reference color is too close to the edge of the screen gamut. "
                f"Each linear RGB component must be between {margin:g} and {1 - margin:g}."
            )

    def pixels_per_degree(self):
        """Physical pixels per degree, small-angle approximation."""
        return self.values["resolution"] * self.values["distance"] * np.pi / 180

    def start(self, answers):
        """Rebuild the online particles from the answers already given."""
        self._particles = ParticleBlock(
            [self.values["lapse_rate"]], [self.values["slope"]],
            [stream(self.settings.root_seed, "online")],
            self.settings.n_phi_online, self.settings,
        )
        for rgb, correct in zip(answers.rgb, answers.correct):
            self.update(rgb, correct)

    def update(self, probe_rgb, correct):
        """Online update. Returns the ESS and the acceptance rate (or None)."""
        displayed = self.transform.chromaticity(np.asarray(probe_rgb))
        ess, acceptance = self._particles.update(displayed[None, :], correct)
        rate = None if np.isnan(acceptance[0]) else float(acceptance[0])
        return float(ess[0]), rate

    def prepare_trial(self, n):
        """Choose the probe of trial n and build its plate."""
        probe = self._psi.choose(self._particles.phi[0], self._particles.weights[0], n)
        quadrant = draw_quadrant(self.settings, n)
        plate = make_plate(self.transform, self.settings, probe.rgb, quadrant, n)
        return PreparedTrial(n, probe, quadrant, plate)
