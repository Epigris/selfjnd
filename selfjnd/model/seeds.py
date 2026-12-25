"""Derivation of the random streams (specification.md, "Gestion des graines")."""

import hashlib

import numpy as np

RULE_VERSION = 1

def sub_seed(root_seed, usage, *indices):
    """First 128 bits of the SHA-256 of 'SelfJND/1/<root>/<usage>/<indices>'."""
    parts = ["SelfJND", RULE_VERSION, root_seed, usage, *indices]
    text = "/".join(str(part) for part in parts)
    digest = hashlib.sha256(text.encode("ascii")).digest()
    return int.from_bytes(digest[:16], "big")

def stream(root_seed, usage, *indices):
    """Independent random generator of one stream."""
    return np.random.Generator(np.random.PCG64(sub_seed(root_seed, usage, *indices)))
