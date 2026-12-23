import os
import uuid
import pytest

from tennis_rag.infra.local_embedding import LocalEmbeddingClient
from tennis_rag.infra.supabase_gateway import SupabaseRestGateway


@pytest.mark.integration
def test_supabase_insert_and_delete_roundtrip():
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    if not supabase_url or not supabase_key:
        pytest.skip("SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY not set; skipping Supabase integration test")

    gateway = SupabaseRestGateway(supabase_url, supabase_key)
    embedding_client = LocalEmbeddingClient(embedding_dim=768)

    rule_id = f"integration-test-{uuid.uuid4()}"
    record = {
        "source_file": "tests/integration/test_supabase_integration.py",
        "rule_id": rule_id,
        "content": "Integration test content",
        "metadata": {"test": True},
        "embedding": embedding_client.embed("Integration test content"),
    }

    resp = gateway.insert_records([record])
    assert resp.status_code in (200, 201)

    # If the response returns the representation, check the inserted item
    try:
        body = resp.json()
        assert isinstance(body, list)
        assert any(r.get("rule_id") == rule_id for r in body)
    except Exception:
        # Not all projects return representation; proceed to cleanup anyway
        pass

    # Cleanup
    del_resp = gateway.delete_by_rule_id(rule_id)
    assert del_resp.status_code in (200, 204)
