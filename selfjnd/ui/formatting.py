"""Text of the values shown in the data panel (interface.md, "DonnéesP").

Conventions:
- quantities of any sign:   median -(median-q5)/+(q95-median)
- positive scales:          median ÷(median/q5)/×(q95/median)
- no uncertainty, or a ratio that would divide by 0: the first form.
"""

import math

NEGLIGIBLE = 1e-9  # relative width below which an uncertainty is written 0

def _decimals(uncertainty):
    """Decimals that keep two significant digits of an uncertainty."""
    return max(0, 1 - math.floor(math.log10(uncertainty)))

def format_exact(value):
    return f"{value:.10g}"

def format_additive(median, q5, q95):
    below, above = median - q5, q95 - median
    widest = max(below, above)
    if widest <= NEGLIGIBLE * max(abs(median), 1e-12):
        return f"{format_exact(median)} -0/+0"
    decimals = _decimals(widest)
    return f"{median:z.{decimals}f} -{below:.{decimals}f}/+{above:.{decimals}f}"

def format_multiplicative(median, q5, q95):
    if q5 <= 0 or q95 / q5 - 1 <= NEGLIGIBLE:
        return format_additive(median, q5, q95)
    return f"{median:.3g} ÷{median / q5:.2f}/×{q95 / median:.2f}"

def format_prior(prior, is_scale=False):
    quantiles = [prior.quantile(q) for q in (0.5, 0.05, 0.95)]
    return (format_multiplicative if is_scale else format_additive)(*quantiles)
