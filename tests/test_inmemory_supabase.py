from tennis_rag.infra.inmemory_supabase import InMemorySupabaseGateway


def test_inmemory_gateway_stores_records():
    gw = InMemorySupabaseGateway()
    recs = [{"a": 1}, {"a": 2}]

    resp = gw.insert_records(recs)
    assert resp["inserted"] == 2
    assert len(gw.batches) == 1
    assert gw.batches[0] == recs
    assert gw.records == recs


def test_inmemory_gateway_multiple_batches():
    gw = InMemorySupabaseGateway()
    gw.insert_records([{"a": 1}])
    gw.insert_records([{"a": 2}, {"a": 3}])
    assert len(gw.batches) == 2
    assert len(gw.records) == 3
