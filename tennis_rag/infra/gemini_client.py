"""Gemini embedding client wrapper.

This module provides `GeminiEmbeddingClient` which wraps the Google Gemini
embedding API. In restricted environments the module may fail to import;
we print a short warning to help troubleshooting and fall back to local
embeddings in tests.
"""

from typing import Any, List
import numpy as np


class GeminiEmbeddingClient:
    def __init__(self, api_key: str, embedding_dim: int = 768, genai_module: Any = None):
        self.api_key = api_key
        self.embedding_dim = embedding_dim
        # Allow injection of mocked genai module in tests
        if genai_module:
            self._genai = genai_module
        else:
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                self._genai = genai
            except Exception as e:
                # Leave _genai as None and raise on use; print a short warning for clarity
                print("⚠️ Gemini client 초기화 실패 (네트워크/환경 문제일 수 있음). 로컬 임베딩으로 대체하세요.")
                self._genai = None

    def embed(self, text: str) -> List[float]:
        if not self._genai:
            raise RuntimeError("Gemini client not configured")

        result = self._genai.embed_content(
            model="models/gemini-embedding-001",
            content=text,
            task_type="retrieval_document",
            output_dimensionality=self.embedding_dim,
        )

        embedding_vector = None
        if isinstance(result, dict) and 'embedding' in result:
            embedding_vector = result['embedding']
        elif hasattr(result, 'embedding'):
            embedding_vector = getattr(result, 'embedding')

        if embedding_vector is None:
            raise RuntimeError("임베딩을 추출할 수 없습니다.")

        arr = np.array(embedding_vector, dtype=float)
        if arr.size != self.embedding_dim:
            if arr.size > self.embedding_dim:
                arr = arr[:self.embedding_dim]
            else:
                pad = np.zeros(self.embedding_dim - arr.size, dtype=float)
                arr = np.concatenate([arr, pad])
        norm = np.linalg.norm(arr)
        if norm > 0:
            arr = arr / norm
        return arr.tolist()
