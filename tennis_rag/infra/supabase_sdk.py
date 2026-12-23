"""Supabase SDK adapter.

This adapter wraps an instantiated `supabase` client (from supabase-py) so
that tests can inject a fake client and the runtime can use the real SDK if
available. If the SDK is not installed, creating this adapter will raise an
informative error.
"""

from typing import List, Dict, Any, Optional


class SupabaseSdkGateway:
    """Adapter that uses the official supabase-py client when available.

    This class accepts an optional already-instantiated client for easier testing.
    """

    def __init__(self, supabase_url: str, api_key: str, client: Optional[Any] = None):
        self._rest_url = supabase_url
        self._api_key = api_key
        if client is not None:
            self.client = client
        else:
            try:
                from supabase import create_client

                self.client = create_client(supabase_url, api_key)
            except Exception as e:
                raise RuntimeError(f"supabase client 초기화 실패: {e}")

    def insert_records(self, records: List[Dict[str, Any]]):
        """Insert a list of records using supabase client table insert.

        If an error occurs, log and continue.
        """
        try:
            res = self.client.table("tennis_rules").insert(records).execute()
            return res
        except Exception as e:
            # Keep behavior simple for now: print and continue
            print(f"Supabase SDK 삽입 실패: {e}")
            return None
