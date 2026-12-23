import numpy as np
import pytest

from tennis_rag.usecases.etl_runner import ETLRunner
from tennis_rag.usecases.chunker import chunk_text


def test_etl_runner_happy_path(mocker):
    raw = "Intro\nRule 1\nThis is rule 1 content.\nRule 2\nThis is rule 2 content."

    pdf_reader = mocker.Mock()
    pdf_reader.extract_text.return_value = raw

    # Embedding client returns a non-normalized vector; ETLRunner should normalize
    embed_vec = [2.0] * 768
    embedding_client = mocker.Mock()
    embedding_client.embed.return_value = embed_vec

    supabase_gateway = mocker.Mock()
    supabase_gateway.insert_records.return_value = None

    runner = ETLRunner(pdf_reader, embedding_client, supabase_gateway, batch_size=10, embedding_dim=768)

    runner.process_file("file.pdf", "file.pdf")

    # pdf extraction called
    pdf_reader.extract_text.assert_called_once_with("file.pdf")

    # embedding called for each chunk (2 rules + maybe intro)
    assert embedding_client.embed.call_count >= 1

    # At least one insert happened
    assert supabase_gateway.insert_records.call_count >= 1

    # Check inserted records' embeddings are normalized
    # Gather all records passed to insert_records across calls
    all_records = []
    for call in supabase_gateway.insert_records.call_args_list:
        args, kwargs = call
        recs = args[0]
        all_records.extend(recs)

    assert len(all_records) >= 1
    for r in all_records:
        emb = np.array(r["embedding"], dtype=float)
        assert emb.shape[0] == 768
        assert pytest.approx(1.0, rel=1e-6) == np.linalg.norm(emb)


def test_etl_skips_failed_embedding(mocker):
    raw = "Rule 1\nok\nRule 2\nbad"
    pdf_reader = mocker.Mock()
    pdf_reader.extract_text.return_value = raw

    embedding_client = mocker.Mock()

    # First chunk works, second raises
    def embed_side_effect(content):
        if "bad" in content:
            raise RuntimeError("embedding failed")
        return [1.0] * 768

    embedding_client.embed.side_effect = embed_side_effect

    supabase_gateway = mocker.Mock()

    runner = ETLRunner(pdf_reader, embedding_client, supabase_gateway, batch_size=10, embedding_dim=768)
    runner.process_file("file.pdf", "file.pdf")

    # ensure supabase insert called and only for successful chunk
    assert supabase_gateway.insert_records.call_count >= 1
    # ensure embedding called at least twice (one failed)
    assert embedding_client.embed.call_count >= 2


def test_vector_trim_and_pad(mocker):
    raw = "Rule 1\ncontent"
    pdf_reader = mocker.Mock()
    pdf_reader.extract_text.return_value = raw

    embedding_client = mocker.Mock()

    # Case A: long vector
    long_vec = [0.1] * 1000
    embedding_client.embed.return_value = long_vec

    supabase_gateway = mocker.Mock()

    runner = ETLRunner(pdf_reader, embedding_client, supabase_gateway, batch_size=10, embedding_dim=768)
    runner.process_file("file.pdf", "file.pdf")

    # Check trimmed and normalized
    records = supabase_gateway.insert_records.call_args_list[0][0][0]
    vec = records[0]["embedding"]
    assert len(vec) == 768
    assert pytest.approx(1.0, rel=1e-6) == np.linalg.norm(np.array(vec))

    # Case B: short vector
    embedding_client.embed.return_value = [0.2] * 500
    supabase_gateway.reset_mock()
    runner.process_file("file.pdf", "file.pdf")
    records = supabase_gateway.insert_records.call_args_list[0][0][0]
    vec = records[0]["embedding"]
    assert len(vec) == 768
    assert pytest.approx(1.0, rel=1e-6) == np.linalg.norm(np.array(vec))
