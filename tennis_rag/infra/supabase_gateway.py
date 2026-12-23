"""Simple REST gateway for inserting records into the Supabase `tennis_rules` table.

This module uses Supabase's REST interface as a fallback when the SDK is not
available or desired.
"""

import requests
import json
from typing import List, Dict, Any


class SupabaseRestGateway:
    def __init__(self, supabase_url: str, api_key: str):
        self._rest_url = supabase_url.rstrip("/") + "/rest/v1/tennis_rules"
        self._rest_headers = {
            "apikey": api_key,
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

    def insert_records(self, records: List[Dict[str, Any]]):
        """Insert a list of records in a single POST and return the response object.

        This makes it easier to assert results in integration tests and is more
        efficient than POSTing one record at a time.
        """
        resp = requests.post(self._rest_url, headers=self._rest_headers, json=records)
        if resp.status_code not in [200, 201]:
            # Log and continue (include a short English hint for easier reading)
            print(f"REST API 삽입 실패: {resp.status_code} - {resp.text} (check SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY)")
        return resp

    def delete_by_rule_id(self, rule_id: str):
        """Delete records by rule_id. Returns the response object."""
        url = f"{self._rest_url}?rule_id=eq.{rule_id}"
        resp = requests.delete(url, headers=self._rest_headers)
        if resp.status_code not in [200, 204]:
            print(f"REST API 삭제 실패: {resp.status_code} - {resp.text}")
        return resp
