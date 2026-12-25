"""Summary of the weighted particles (specification.md, "Exploiter les échantillons")."""

from dataclasses import dataclass

import numpy as np

from selfjnd.model import ellipse

# Quantities reported to the user: name -> function of phi.
REPORTED = {
    "s_ellipse": lambda phi: phi[..., 0],
    "u_ellipse": lambda phi: phi[..., 1],
    "v_ellipse": lambda phi: phi[..., 2],
    "semi_minor_axis": ellipse.semi_minor_axis,
    "semi_major_axis": ellipse.semi_major_axis,
    "inclination": ellipse.inclination,
}

QUANTILES = {"q5": 0.05, "median": 0.5, "q95": 0.95}

@dataclass
class Posterior:
    """What is stored for a session after an offline propagation."""

    n_trials: int
    summary: dict  # reported quantity -> statistics
    sample: list  # joint draws of (eta, phi), as dictionaries, for the graph
    diagnostics: dict  # arrays "ess" and "acceptance", shape (n_eta, n_trials)

def weighted_quantile(values, weights, q):
    """First sorted value whose cumulated weight reaches q."""
    order = np.argsort(values, axis=None)
    cumulated = np.cumsum(weights.ravel()[order])
    index = np.searchsorted(cumulated, q * cumulated[-1], side="left")
    return float(values.ravel()[order[index]])

def _recenter_angles(angles, weights):
    """Shift axis angles by multiples of pi to surround their mean direction.

    An axis at 89° is close to an axis at -89°: without this, the quantiles of
    an ellipse close to vertical would be meaningless.
    """
    mean_direction = np.angle((weights * np.exp(2j * angles)).sum()) / 2
    return mean_direction + (angles - mean_direction + np.pi / 2) % np.pi - np.pi / 2

def monte_carlo_variance(values, weights, ess):
    """Total, intra-eta and inter-eta Monte Carlo variances of the mean.

    values and weights have shape (n_eta, n_phi); each row of weights sums to 1.
    """
    n_eta = len(values)
    means = (weights * values).sum(axis=1)
    variances = (weights * (values - means[:, None]) ** 2).sum(axis=1)
    intra = float((variances / ess).sum() / n_eta**2)
    total = float(means.var(ddof=1) / n_eta) if n_eta >= 2 else intra
    return {"total": total, "intra": intra, "inter": max(total - intra, 0.0)}

def summarize(phi, weights, ess):
    """Statistics of every reported quantity. Rows are the draws eta_i."""
    summary = {}
    for name, function in REPORTED.items():
        values = function(phi)
        if name == "inclination":
            values = _recenter_angles(values, weights)
        statistics = {key: weighted_quantile(values, weights, q)
                      for key, q in QUANTILES.items()}
        statistics["mean"] = float((weights * values).sum() / len(weights))
        statistics["monte_carlo_variance"] = monte_carlo_variance(values, weights, ess)
        summary[name] = statistics
    return summary

def draw_joint_sample(eta_values, phi, weights, size, rng):
    """Draw (eta_i, phi_ij) couples with probabilities W_ij."""
    probabilities = weights.ravel() / weights.sum()
    chosen = rng.choice(probabilities.size, size=size, p=probabilities)
    rows, columns = np.unravel_index(chosen, weights.shape)
    return [
        {"eta": eta_values[i], "phi": [float(x) for x in phi[i, j]]}
        for i, j in zip(rows, columns)
    ]
