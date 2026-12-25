"""Psychometric function (specification.md, "Fonction psychométrique")."""

import numpy as np

GUESS_RATE = 0.25  # four possible positions
TINY = 1e-300  # keeps the logarithm finite if the lapse rate is almost 0

def probability_correct(squared_distance, slope, lapse_rate):
    """psi(d), written with d² to avoid a square root."""
    detection = -np.expm1(-np.log(2) * squared_distance ** (slope / 2))
    return GUESS_RATE + (1 - GUESS_RATE - lapse_rate) * detection

def log_likelihood(squared_distance, slope, lapse_rate, correct):
    """Log-probability of the answer `correct` (boolean array)."""
    p = probability_correct(squared_distance, slope, lapse_rate)
    return np.log(np.maximum(np.where(correct, p, 1 - p), TINY))
