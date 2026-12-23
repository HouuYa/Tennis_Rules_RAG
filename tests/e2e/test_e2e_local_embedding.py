import math
import pytest

from tennis_rag.usecases.etl_runner import ETLRunner
from tennis_rag.infra.local_embedding import LocalEmbeddingClient
from tennis_rag.infra.inmemory_supabase import InMemorySupabaseGateway


class DummyPdfReader:
    def __init__(self, text):
        self._text = text

    def extract_text(self, path: str) -> str:
        return self._text


@pytest.mark.e2e
def test_e2e_local_embedding_pipeline():
    raw = "Intro section\nRule 1\nThis is the first rule content.\nRule 2\nThis is the second rule content."
    pdf_reader = DummyPdfReader(raw)

    embedding_client = LocalEmbeddingClient(embedding_dim=768)
    supabase_gateway = InMemorySupabaseGateway()

    runner = ETLRunner(pdf_reader, embedding_client, supabase_gateway, batch_size=10, embedding_dim=768)
    runner.process_file("dummy.pdf", "dummy.pdf")

    # Ensure records were inserted
    assert len(supabase_gateway.records) >= 1

    for r in supabase_gateway.records:
        assert r["source_file"] == "dummy.pdf"
        assert "content" in r
        assert "metadata" in r and "original_len" in r["metadata"]

        emb = r["embedding"]
        assert isinstance(emb, list)
        assert len(emb) == 768
        norm = math.sqrt(sum(x * x for x in emb))
        assert pytest.approx(1.0, rel=1e-6) == norm
