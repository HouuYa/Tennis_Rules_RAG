from typing import List, Dict, Any


class InMemorySupabaseGateway:
    """Simple in-memory gateway used for local E2E tests.

    Collects records inserted and exposes them for assertions.
    """

    def __init__(self):
        self.batches: List[List[Dict[str, Any]]] = []
        self.records: List[Dict[str, Any]] = []

    def insert_records(self, records: List[Dict[str, Any]]):
        # Store batch and flatten into records
        self.batches.append(records)
        self.records.extend(records)
        return {"status": "ok", "inserted": len(records)}
