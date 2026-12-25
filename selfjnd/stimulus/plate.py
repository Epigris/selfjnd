"""Plates of colored dots (specification.md, "Définition géométrique des plaquettes").

Positions are in degrees from the center of the disk, y pointing upwards.
"""

from dataclasses import dataclass

import numpy as np

from selfjnd.model.seeds import stream

# Possible positions of the ring segment, in the order used by the seeds.
QUADRANTS = ("up", "right", "down", "left")

@dataclass(frozen=True)
class Plate:
    centers: np.ndarray  # shape (n, 2)
    diameters: np.ndarray
    rgb: np.ndarray  # 8-bit code of each dot, shape (n, 3)
    background_rgb: tuple
    border_rgb: tuple
    disk_diameter: float
    border_width: float

    @property
    def total_diameter(self):
        """Diameter of the disk with its border, in degrees."""
        return self.disk_diameter + 2 * self.border_width

def draw_quadrant(settings, n):
    index = stream(settings.root_seed, "quadrant", n).integers(len(QUADRANTS))
    return QUADRANTS[index]

def quadrant_of(x, y):
    """Quadrant of each point; quadrants are separated by the lines x² = y²."""
    vertical = np.where(y > 0, "up", "down")
    horizontal = np.where(x > 0, "right", "left")
    return np.where(np.abs(y) > np.abs(x), vertical, horizontal)

def place_dots(rng, settings):
    """Greedy placement: each dot is as large as its neighbors allow."""
    disk_radius = settings.disk_diameter / 2
    gap = settings.dot_gap_min
    draws = rng.random((settings.dot_n_attempts, 2))
    radii = disk_radius * np.sqrt(draws[:, 0])  # uniform over the disk area
    angles = 2 * np.pi * draws[:, 1]
    attempts = np.column_stack([radii * np.cos(angles), radii * np.sin(angles)])

    centers = np.empty_like(attempts)
    dot_radii = np.empty(len(attempts))
    count = 0
    for center, distance_to_center in zip(attempts, radii):
        room = disk_radius - distance_to_center
        if count:
            offsets = centers[:count] - center
            distances = np.hypot(offsets[:, 0], offsets[:, 1]) - dot_radii[:count]
            room = min(room, distances.min())
        radius = min(room - gap, settings.dot_diameter_max / 2)
        if radius >= settings.dot_diameter_min / 2:
            centers[count] = center
            dot_radii[count] = radius
            count += 1
    return centers[:count], 2 * dot_radii[:count]

def is_in_target(centers, quadrant, settings):
    """True for the dots whose center is in the ring segment."""
    x, y = (centers / (settings.disk_diameter / 2)).T
    squared = x * x + y * y
    in_ring = ((squared >= settings.ring_inner_radius**2)
               & (squared <= settings.ring_outer_radius**2))
    return in_ring & (quadrant_of(x, y) == quadrant)

def make_plate(transform, settings, probe_rgb, quadrant, n):
    """Build the plate of trial n."""
    rng = stream(settings.root_seed, "dots", n)
    centers, diameters = place_dots(rng, settings)
    # One factor per dot, common to the three channels: only luminance varies.
    amplitude = settings.noise_amplitude
    factors = 1 + rng.uniform(-amplitude, amplitude, len(centers))
    in_target = is_in_target(centers, quadrant, settings)
    rgb = np.where(in_target[:, None], probe_rgb, transform.reference_rgb)
    border = transform.scale_light(transform.reference_rgb, settings.border_luminance_ratio)
    return Plate(
        centers=centers,
        diameters=diameters,
        rgb=transform.scale_light(rgb, factors),
        background_rgb=tuple(transform.reference_rgb.tolist()),
        border_rgb=tuple(border.tolist()),
        disk_diameter=settings.disk_diameter,
        border_width=settings.border_width,
    )
