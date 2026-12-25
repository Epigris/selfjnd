"""Sequential Monte Carlo on the ellipse (specification.md, "Algorithme de propagation").

A ParticleBlock follows several draws eta_i at once. The online mode uses a
block of one draw, the offline mode uses many blocks. Array axes are always
(draw i, particle j, ...).
"""

import numpy as np

from selfjnd.model.ellipse import precision, squared_distance
from selfjnd.model.psychometric import log_likelihood
from selfjnd.model.settings import ELLIPSE_NAMES

TRIALS_PER_CHUNK = 32  # keeps temporary arrays inside the processor cache

def systematic_resampling(weights, n, uniform):
    """Indices of n particles drawn by systematic resampling."""
    thresholds = (np.arange(n) + uniform) / n
    cumulated = np.cumsum(weights)
    cumulated /= cumulated[-1]
    indices = np.searchsorted(cumulated, thresholds, side="right")
    return np.minimum(indices, len(weights) - 1)

def normalize_log_weights(log_weights):
    """Log-sum-exp normalization along the last axis."""
    shifted = log_weights - log_weights.max(axis=-1, keepdims=True)
    return shifted - np.log(np.exp(shifted).sum(axis=-1, keepdims=True))

def weighted_covariance(phi, weights):
    centered = phi - (weights[..., None] * phi).sum(axis=1, keepdims=True)
    return np.swapaxes(centered * weights[..., None], 1, 2) @ centered

class ParticleBlock:
    def __init__(self, lapse_rates, slopes, rngs, n_phi, settings):
        """One lapse rate, one slope and one random generator per draw eta_i."""
        self.settings = settings
        self.n_phi = n_phi
        self.rngs = rngs
        self.lapse_rates = np.asarray(lapse_rates, dtype=float)[:, None]
        self.slopes = np.asarray(slopes, dtype=float)[:, None]
        priors = [settings.ellipse_priors[name] for name in ELLIPSE_NAMES]
        self._prior_means = np.array([prior.mean for prior in priors])
        self._prior_stds = np.array([prior.std for prior in priors])

        normals = np.stack([rng.standard_normal((n_phi, 3)) for rng in rngs])
        self.phi = self._prior_means + self._prior_stds * normals
        self.log_weights = np.full(self.phi.shape[:2], -np.log(n_phi))
        self.cumulated_log_likelihood = np.zeros(self.phi.shape[:2])
        self._probes = np.empty((len(rngs), 0, 2))
        self._answers = np.empty(0, dtype=bool)

    @property
    def weights(self):
        return np.exp(self.log_weights)

    def effective_sample_size(self):
        return 1 / (self.weights**2).sum(axis=1)

    def update(self, probes, correct):
        """Take one answer into account.

        probes: position of the displayed probe for each draw eta_i, shape (B, 2).
        Returns, for each draw, the ESS and the Metropolis-Hastings acceptance
        rate (NaN when the particles were not rejuvenated).
        """
        self._remember(probes, correct)
        everyone = np.arange(len(self.rngs))
        increment = self._log_likelihood(self.phi, everyone, last_only=True)
        self.cumulated_log_likelihood += increment
        self.log_weights = normalize_log_weights(self.log_weights + increment)

        ess = self.effective_sample_size()
        acceptance = np.full(len(self.rngs), np.nan)
        degenerate = np.flatnonzero(ess < self.settings.ess_threshold_ratio * self.n_phi)
        if degenerate.size:
            acceptance[degenerate] = self._rejuvenate(degenerate)
        return ess, acceptance

    def _remember(self, probes, correct):
        self._probes = np.concatenate([self._probes, probes[:, None, :]], axis=1)
        self._answers = np.append(self._answers, bool(correct))

    def _log_likelihood(self, phi, draws, last_only=False):
        """Log-likelihood of phi (D, n_phi, 3), over all trials or the last one."""
        n_trials = len(self._answers)
        first = n_trials - 1 if last_only else 0
        matrices = [c[..., None] for c in precision(phi)]
        slopes = self.slopes[draws][..., None]
        lapse_rates = self.lapse_rates[draws][..., None]
        total = np.zeros(phi.shape[:2])
        for start in range(first, n_trials, TRIALS_PER_CHUNK):
            chunk = slice(start, start + TRIALS_PER_CHUNK)
            probes = self._probes[draws, chunk][:, None]
            d2 = squared_distance(matrices, probes[..., 0], probes[..., 1])
            terms = log_likelihood(d2, slopes, lapse_rates, self._answers[chunk])
            total += terms.sum(axis=-1)
        return total

    def _log_prior(self, phi):
        # Additive constants cancel out in the acceptance ratio.
        return -0.5 * (((phi - self._prior_means) / self._prior_stds) ** 2).sum(axis=-1)

    # Rejuvenation of the degenerate draws

    def _rejuvenate(self, draws):
        factors = self._proposal_factors(draws)
        self._resample(draws)
        rates = [self._metropolis_step(draws, factors)
                 for _ in range(self.settings.n_mcmc_steps)]
        self.log_weights[draws] = -np.log(self.n_phi)
        return np.mean(rates, axis=0)

    def _proposal_factors(self, draws):
        """Cholesky factors of the proposal covariances."""
        cov = weighted_covariance(self.phi[draws], self.weights[draws])
        jitter = self.settings.covariance_jitter * np.eye(3)
        return np.linalg.cholesky(self.settings.proposal_scale * cov + jitter)

    def _resample(self, draws):
        weights = self.weights
        for i in draws:
            chosen = systematic_resampling(weights[i], self.n_phi, self.rngs[i].random())
            self.phi[i] = self.phi[i, chosen]
            self.cumulated_log_likelihood[i] = self.cumulated_log_likelihood[i, chosen]

    def _metropolis_step(self, draws, factors):
        normals = np.stack([self.rngs[i].standard_normal((self.n_phi, 3)) for i in draws])
        uniforms = np.stack([self.rngs[i].random(self.n_phi) for i in draws])
        current = self.phi[draws]
        current_ll = self.cumulated_log_likelihood[draws]
        proposal = current + normals @ np.swapaxes(factors, 1, 2)
        proposal_ll = self._log_likelihood(proposal, draws)

        log_ratio = (self._log_prior(proposal) + proposal_ll
                     - self._log_prior(current) - current_ll)
        with np.errstate(divide="ignore"):  # a uniform draw may be exactly 0
            accepted = np.log(uniforms) < log_ratio
        self.phi[draws] = np.where(accepted[..., None], proposal, current)
        self.cumulated_log_likelihood[draws] = np.where(accepted, proposal_ll, current_ll)
        return accepted.mean(axis=1)
