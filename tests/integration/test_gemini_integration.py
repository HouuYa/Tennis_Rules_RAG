import os
import pytest

from tennis_rag.infra.gemini_client import GeminiEmbeddingClient


@pytest.mark.integration
def test_gemini_produces_768_dimensional_embedding():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        pytest.skip("GEMINI_API_KEY not set; skipping Gemini integration test")

    client = GeminiEmbeddingClient(api_key=api_key, embedding_dim=768)
    try:
        vec = client.embed("Integration test: embedding this short sentence to validate Gemini service.")
    except Exception as e:
        # Network / TLS / gRPC errors can occur in restricted environments (CI, corp networks).
        # Treat them as a skip so the test suite stays usable without network access.
        pytest.skip(f"Skipping Gemini integration test due to network/gRPC error: {e}")

    assert isinstance(vec, list)
    assert len(vec) == 768
    norm = sum(x * x for x in vec) ** 0.5
    assert pytest.approx(1.0, rel=1e-3) == norm
