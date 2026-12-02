"""SeedManager for deterministic, reproducible synthetic generation."""

import hashlib
import random
import numpy as np


class SeedManager:
    """Derives deterministic sub-seeds per domain and record index."""

    def __init__(self, master_seed: int) -> None:
        self.master_seed = int(master_seed)

    def derive_seed(self, namespace: str) -> int:
        digest = hashlib.sha256(f"{self.master_seed}:{namespace}".encode("utf-8")).digest()
        return int.from_bytes(digest[:8], "big")

    def rng(self, namespace: str) -> random.Random:
        return random.Random(self.derive_seed(namespace))

    def np_rng(self, namespace: str) -> np.random.Generator:
        return np.random.default_rng(self.derive_seed(namespace))
