"""Prior distributions of the uncertain parameters.

Every level A or B parameter owns a Prior. In v0, all level B parameters use
Dirac. To give one of them an uncertainty in v1, store another family instead:
storage, sampling and inference already accept any class listed in FAMILIES.
"""

import math
from dataclasses import asdict, dataclass, replace
from statistics import NormalDist

@dataclass(frozen=True)
class Dirac:
    """Point mass: the parameter is known exactly."""

    value: float

    @property
    def nominal(self):
        return self.value

    def with_nominal(self, value):
        return replace(self, value=value)

    def sample(self, rng, size=None):
        # No random number is consumed.
        return self.value if size is None else [self.value] * size

    def quantile(self, q):
        return self.value

@dataclass(frozen=True)
class Normal:
    mean: float
    std: float

    @property
    def nominal(self):
        return self.mean

    def with_nominal(self, value):
        return replace(self, mean=value)

    def sample(self, rng, size=None):
        return rng.normal(self.mean, self.std, size)

    def quantile(self, q):
        return NormalDist(self.mean, self.std).inv_cdf(q)

@dataclass(frozen=True)
class LogNormal:
    """Positive parameter whose logarithm is normal."""

    median: float
    log_std: float

    @property
    def nominal(self):
        return self.median

    def with_nominal(self, value):
        return replace(self, median=value)

    def sample(self, rng, size=None):
        return rng.lognormal(math.log(self.median), self.log_std, size)

    def quantile(self, q):
        return self.median * math.exp(NormalDist(0, self.log_std).inv_cdf(q))

FAMILIES = {"dirac": Dirac, "normal": Normal, "log_normal": LogNormal}

def prior_to_dict(prior):
    family = next(name for name, cls in FAMILIES.items() if type(prior) is cls)
    return {"family": family, **asdict(prior)}

def prior_from_dict(data):
    arguments = {key: value for key, value in data.items() if key != "family"}
    return FAMILIES[data["family"]](**arguments)
