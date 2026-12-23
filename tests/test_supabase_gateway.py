import requests
import pytest

from tennis_rag.infra.supabase_gateway import SupabaseRestGateway


class DummyResponse:
    def __init__(self, status_code=201, text="ok", json_data=None):
        self.status_code = status_code
        self.text = text
        self._json = json_data or []

    def json(self):
        return self._json


def test_supabase_rest_gateway_posts_correctly(mocker):
    mock_post = mocker.patch("tennis_rag.infra.supabase_gateway.requests.post")
    mock_post.return_value = DummyResponse(201, "created", json_data=[{"a": 1}])

    gateway = SupabaseRestGateway("https://example.supabase.co", "sb_key")
    resp = gateway.insert_records([{"a": 1}])

    assert mock_post.called
    args, kwargs = mock_post.call_args
    assert "https://example.supabase.co/rest/v1/tennis_rules" in args[0]
    # payload should be a list
    assert isinstance(kwargs.get("json"), list)
    assert resp.json() == [{"a": 1}]


def test_supabase_rest_gateway_logs_on_failure(mocker):
    mock_post = mocker.patch("tennis_rag.infra.supabase_gateway.requests.post")
    mock_post.return_value = DummyResponse(400, "bad request")

    gateway = SupabaseRestGateway("https://example.supabase.co", "sb_key")
    resp = gateway.insert_records([{"a": 1}])

    assert mock_post.called
    assert resp.status_code == 400
