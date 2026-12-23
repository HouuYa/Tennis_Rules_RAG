import numpy as np

from tennis_rag.infra.local_embedding import LocalEmbeddingClient


def test_local_embedding_is_deterministic_and_normalized():
    client = LocalEmbeddingClient(embedding_dim=768)
    a = client.embed("same text")
    b = client.embed("same text")
    c = client.embed("different")

    assert isinstance(a, list)
    assert len(a) == 768
    assert np.allclose(np.linalg.norm(a), 1.0)
    assert a == b
    assert a != c
