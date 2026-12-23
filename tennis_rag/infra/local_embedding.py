import hashlib
import numpy as np
from typing import List


class LocalEmbeddingClient:
    def __init__(self, embedding_dim: int = 768):
        self.embedding_dim = embedding_dim

    def embed(self, text: str) -> List[float]:
        h = hashlib.sha256(text.encode("utf-8")).digest()
        seed = int.from_bytes(h[:8], "big") % (2**32)
        rng = np.random.RandomState(seed)
        vec = rng.normal(size=self.embedding_dim).astype(float)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = (vec / norm).astype(float)
        return vec.tolist()
