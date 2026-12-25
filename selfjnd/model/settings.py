"""Certain and numerical parameters of a session (parametres_notations.md).

They are copied into each session when it is created, so that later changes of
the defaults never alter an existing session.
"""

import secrets
from dataclasses import asdict, dataclass, field, fields
from math import log

from selfjnd.model.parameters import priors_from_dict, priors_to_dict
from selfjnd.model.priors import Normal

ELLIPSE_NAMES = ("s_ellipse", "u_ellipse", "v_ellipse")

def default_ellipse_priors():
    """Level A priors: independent normal distributions."""
    return {
        "s_ellipse": Normal(log(0.006), 0.7),
        "u_ellipse": Normal(0.0, 0.6),
        "v_ellipse": Normal(0.0, 0.6),
    }

@dataclass(frozen=True)
class SessionSettings:
    # Level A priors
    ellipse_priors: dict = field(default_factory=default_ellipse_priors)
    # Color space constants
    k_LM: float = 1.0
    k_S: float = 0.05
    k_lum: float = 1.0
    # Plate geometry (degrees, except the relative radii)
    disk_diameter: float = 4.0
    ring_inner_radius: float = 0.4
    ring_outer_radius: float = 0.8
    dot_diameter_min: float = 0.08
    dot_diameter_max: float = 0.25
    dot_gap_min: float = 0.02
    dot_n_attempts: int = 10000
    border_width: float = 0.05
    border_luminance_ratio: float = 0.8
    # Course of a trial (seconds)
    adaptation_duration: float = 5.0
    max_display_duration: float = 8.0
    min_response_onset_interval: float = 1.0
    # Numerical parameters
    noise_amplitude: float = 0.1
    n_eta: int = 1000
    n_phi_offline: int = 500
    n_phi_online: int = 1000
    ess_threshold_ratio: float = 0.5
    n_mcmc_steps: int = 5
    proposal_scale: float = 2.38**2 / 3
    covariance_jitter: float = 1e-8
    psi_n_directions: int = 24
    psi_n_radii: int = 12
    psi_radius_factor_min: float = 0.25
    psi_radius_factor_max: float = 4.0
    psi_gamut_margin: float = 0.1
    psi_n_particles: int = 1000
    psi_random_probe_rate: float = 0.1
    psi_n_initial_random: int = 0
    root_seed: int = field(default_factory=lambda: secrets.randbelow(2**32))
    replicate_index: int = 0

    def to_dict(self):
        data = asdict(self)
        data["ellipse_priors"] = priors_to_dict(self.ellipse_priors)
        return data

    @classmethod
    def from_dict(cls, data):
        known = {item.name for item in fields(cls)}
        arguments = {name: value for name, value in data.items() if name in known}
        arguments["ellipse_priors"] = priors_from_dict(data["ellipse_priors"])
        return cls(**arguments)
