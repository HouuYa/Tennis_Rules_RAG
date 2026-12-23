import pytest


def test_gemini_client_calls_api(mocker):
    # We will import inside test to allow monkeypatching
    mock_genai = mocker.Mock()
    mock_response = {"embedding": [0.1] * 768}
    mock_genai.embed_content.return_value = mock_response

    # Lazy import to patch in module
    from tennis_rag.infra.gemini_client import GeminiEmbeddingClient

    client = GeminiEmbeddingClient(api_key="dummy", embedding_dim=768, genai_module=mock_genai)
    vec = client.embed("test")

    assert isinstance(vec, list)
    assert len(vec) == 768
    assert pytest.approx(1.0, rel=1e-6) == pytest.approx((sum(x*x for x in vec))**0.5, rel=1e-6)
    mock_genai.embed_content.assert_called_once()
