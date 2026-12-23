import pytest


class DummyTable:
    def __init__(self):
        self._data = []

    def insert(self, records):
        class Exec:
            def execute(inner):
                return {"status": "ok", "inserted": len(records)}

        self._data.extend(records)
        return Exec()


class DummyClient:
    def __init__(self):
        self._table = DummyTable()

    def table(self, name):
        return self._table


def test_supabase_sdk_gateway_inserts(mocker):
    from tennis_rag.infra.supabase_sdk import SupabaseSdkGateway

    client = DummyClient()
    gw = SupabaseSdkGateway("https://example.supabase.co", "sb_key", client=client)

    resp = gw.insert_records([{"a": 1}])
    assert resp is not None


def test_supabase_sdk_gateway_handles_errors(mocker):
    from tennis_rag.infra.supabase_sdk import SupabaseSdkGateway

    class BadClient:
        def table(self, name):
            class T:
                def insert(self, records):
                    class Exec:
                        def execute(inner):
                            raise RuntimeError("fail")

                    return Exec()

            return T()

    gw = SupabaseSdkGateway("https://example.supabase.co", "sb_key", client=BadClient())
    resp = gw.insert_records([{"a": 1}])
    assert resp is None
