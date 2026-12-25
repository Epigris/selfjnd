"""Offline propagation of all uncertainties (specification.md, "Algorithme de propagation").

The trials are replayed for n_eta draws of the level B parameters. The draws
are processed by independent blocks, spread over the processor cores. Each
draw owns its random streams, so the result does not depend on the block size.
"""

import os
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import numpy as np

from selfjnd.inference.particles import ParticleBlock
from selfjnd.inference.posterior import Posterior, draw_joint_sample, summarize
from selfjnd.model.colorimetry import ColorTransform, InvalidParameters
from selfjnd.model.parameters import SPEC_BY_NAME
from selfjnd.model.seeds import stream

DRAWS_PER_BLOCK = 20
MAX_REJECTIONS = 1000
GRAPH_SAMPLE_SIZE = 100

class PropagationError(RuntimeError):
    """The propagation cannot be completed."""

class PropagationCancelled(Exception):
    """The user asked to stop."""

@dataclass(frozen=True)
class Answers:
    """Answered trials of a session: 8-bit probe codes and correctness."""

    rgb: np.ndarray  # shape (n, 3)
    correct: np.ndarray  # shape (n,)

class Progress:
    """Thread-safe step counter which can also stop the computation."""

    def __init__(self, total, report=None, is_cancelled=None):
        self.total = total
        self._done = 0
        self._report = report or (lambda done, total: None)
        self._is_cancelled = is_cancelled or (lambda: False)
        self._lock = threading.Lock()

    def step(self):
        if self._is_cancelled():
            raise PropagationCancelled
        with self._lock:
            self._done += 1
            self._report(self._done, self.total)

def draw_eta(priors, settings, i):
    """Draw eta_i from its prior, rejecting physically impossible values."""
    rng = stream(settings.root_seed, "eta", settings.replicate_index, i)
    for _ in range(MAX_REJECTIONS):
        values = {name: prior.sample(rng) for name, prior in priors.items()}
        if any(SPEC_BY_NAME[name].error(value) for name, value in values.items()):
            continue
        try:
            return values, ColorTransform(values, settings)
        except InvalidParameters:
            continue
    raise PropagationError(
        "The parameters of the screen, color or user are physically impossible, "
        "or their priors almost never give a possible screen."
    )

def _run_block(priors, settings, answers, indices, progress):
    """Replay the whole session for a few draws eta_i."""
    draws = [draw_eta(priors, settings, i) for i in indices]
    probes = np.stack([transform.chromaticity(answers.rgb) for _, transform in draws])
    block = ParticleBlock(
        lapse_rates=[values["lapse_rate"] for values, _ in draws],
        slopes=[values["slope"] for values, _ in draws],
        rngs=[stream(settings.root_seed, "offline", settings.replicate_index, i)
              for i in indices],
        n_phi=settings.n_phi_offline,
        settings=settings,
    )
    diagnostics = []
    for n, correct in enumerate(answers.correct):
        diagnostics.append(block.update(probes[:, n], correct))
        progress.step()
    return [values for values, _ in draws], block, diagnostics

def _run_all_blocks(priors, settings, answers, report, is_cancelled):
    all_indices = range(1, settings.n_eta + 1)
    blocks = [all_indices[start:start + DRAWS_PER_BLOCK]
              for start in range(0, settings.n_eta, DRAWS_PER_BLOCK)]
    progress = Progress(len(blocks) * len(answers.correct), report, is_cancelled)
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        futures = [pool.submit(_run_block, priors, settings, answers, indices, progress)
                   for indices in blocks]
        try:
            return [future.result() for future in futures]
        except BaseException:
            pool.shutdown(wait=True, cancel_futures=True)
            raise

def _stack_diagnostics(results, n_trials):
    """Gather ESS and acceptance rates in arrays (n_eta, n_trials)."""
    if n_trials == 0:
        return {}
    blocks = [np.array(diagnostics, dtype=np.float32) for _, _, diagnostics in results]
    stacked = np.concatenate(blocks, axis=2)  # (trial, ess or acceptance, draw)
    return {"ess": stacked[:, 0].T, "acceptance": stacked[:, 1].T}

def propagate(priors, settings, answers, report=None, is_cancelled=None):
    """Compute the cut posterior distribution of a session.

    priors: prior of each level B or C parameter (screen, color and user).
    """
    results = _run_all_blocks(priors, settings, answers, report, is_cancelled)
    eta_values = [values for block_values, _, _ in results for values in block_values]
    phi = np.concatenate([block.phi for _, block, _ in results])
    weights = np.concatenate([block.weights for _, block, _ in results])
    ess = np.concatenate([block.effective_sample_size() for _, block, _ in results])
    plot_rng = stream(settings.root_seed, "plot")
    return Posterior(
        n_trials=len(answers.correct),
        summary=summarize(phi, weights, ess),
        sample=draw_joint_sample(eta_values, phi, weights, GRAPH_SAMPLE_SIZE, plot_rng),
        diagnostics=_stack_diagnostics(results, len(answers.correct)),
    )
