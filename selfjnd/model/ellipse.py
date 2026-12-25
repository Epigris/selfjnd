"""Discrimination ellipse (specification.md, "Description de l'ellipse").

phi is an array whose last axis holds (s, u, v).
"""

import numpy as np

def _sinh_ratio(epsilon):
    """sinh(epsilon) / epsilon, extended by 1 at 0."""
    safe = np.where(epsilon == 0, 1, epsilon)
    return np.where(epsilon == 0, 1, np.sinh(safe) / safe)

def _coefficients(phi, sign):
    s, u, v = np.moveaxis(np.asarray(phi), -1, 0)
    epsilon = np.hypot(u, v)
    scale = np.exp(sign * 2 * s)
    diagonal = scale * np.cosh(epsilon)
    deviation = sign * scale * _sinh_ratio(epsilon)
    return diagonal + deviation * u, deviation * v, diagonal - deviation * u

def covariance(phi):
    """Coefficients (xx, xy, yy) of Sigma."""
    return _coefficients(phi, 1)

def precision(phi):
    """Coefficients (xx, xy, yy) of the inverse of Sigma."""
    return _coefficients(phi, -1)

def squared_distance(precision_coefficients, x, y):
    """Squared normalized distance d² of the probes (x, y)."""
    xx, xy, yy = precision_coefficients
    return xx * (x * x) + 2 * xy * (x * y) + yy * (y * y)

def semi_minor_axis(phi):
    return np.exp(phi[..., 0] - np.hypot(phi[..., 1], phi[..., 2]) / 2)

def semi_major_axis(phi):
    return np.exp(phi[..., 0] + np.hypot(phi[..., 1], phi[..., 2]) / 2)

def inclination(phi):
    """Angle of the major axis, in radians, in ]-pi/2, pi/2]."""
    angle = np.arctan2(phi[..., 2], phi[..., 1]) / 2
    return np.where(angle <= -np.pi / 2, np.pi / 2, angle)

def outline(phi, n_points=181):
    """Points of one ellipse, for drawing."""
    phi = np.asarray(phi)
    t = np.linspace(0, 2 * np.pi, n_points)
    major = semi_major_axis(phi) * np.cos(t)
    minor = semi_minor_axis(phi) * np.sin(t)
    angle = inclination(phi)
    x = major * np.cos(angle) - minor * np.sin(angle)
    y = major * np.sin(angle) + minor * np.cos(angle)
    return np.column_stack([x, y])
