"""ETL runner orchestration.

This module exposes `ETLRunner` which glues together a PDF reader, an embedding
client and a Supabase gateway to process files end-to-end.
"""

from typing import Any, List
import math
import numpy as np
from tennis_rag.usecases.chunker import chunk_text


class ETLRunner:
    def __init__(self, pdf_reader: Any, embedding_client: Any, supabase_gateway: Any, batch_size: int = 10, embedding_dim: int = 768):
        self.pdf_reader = pdf_reader
        self.embedding_client = embedding_client
        self.supabase_gateway = supabase_gateway
        self.batch_size = batch_size
        self.embedding_dim = embedding_dim

    def _normalize(self, vec: List[float]) -> List[float]:
        arr = np.array(vec, dtype=float)
        if arr.size != self.embedding_dim:
            # trim or pad
            if arr.size > self.embedding_dim:
                arr = arr[: self.embedding_dim]
            else:
                pad = np.zeros(self.embedding_dim - arr.size, dtype=float)
                arr = np.concatenate([arr, pad])
        norm = np.linalg.norm(arr)
        if norm > 0:
            arr = arr / norm
        return arr.astype(float).tolist()

    def process_file(self, file_path: str, source_name: str):
        raw_text = self.pdf_reader.extract_text(file_path)
        chunks = chunk_text(raw_text, source_name)

        db_batch = []
        for chunk in chunks:
            content = chunk["content"]
            try:
                emb = self.embedding_client.embed(content)
            except Exception as e:
                # Skip this chunk on embedding failure
                print(f"임베딩 실패: {e} (chunk skipped)")
                continue

            normed = self._normalize(emb)

            record = {
                "source_file": chunk.get("source_file"),
                "rule_id": chunk.get("rule_id"),
                "content": chunk.get("content"),
                "metadata": {"original_len": len(chunk.get("original_content", ""))},
                "embedding": normed,
            }

            db_batch.append(record)

            if len(db_batch) >= self.batch_size:
                try:
                    self.supabase_gateway.insert_records(db_batch)
                except Exception as e:
                    # Log and continue processing remaining chunks
                    print(f"Supabase 삽입 실패: {e} (continuing)")
                db_batch = []

        if db_batch:
            try:
                self.supabase_gateway.insert_records(db_batch)
            except Exception as e:
                print(f"Supabase 삽입 실패: {e}")
