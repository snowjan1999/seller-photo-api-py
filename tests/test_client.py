import json
from seller_photo_api_py import client


def test_normalise_sorts_and_skips_junk():
    body = {"results": [{"score": 0.4, "url": "a"}, {"score": 0.9, "url": "b"}, {"nope": 1}]}
    assert [r["url"] for r in client.normalise(body)] == ["b", "a"]


def test_cache_hit_skips_network(tmp_path):
    img = tmp_path / "q.jpg"
    img.write_bytes(b"123")
    c = client.HostedClient(url="http://invalid.example", cache_dir=str(tmp_path / "c"))
    c._cache_path(b"123").write_text(json.dumps({"results": []}))
    assert c.search(img) == {"results": []}


def test_missing_url_is_explained(tmp_path):
    img = tmp_path / "q.jpg"
    img.write_bytes(b"1")
    c = client.HostedClient(url="", cache_dir=str(tmp_path / "c"))
    try:
        c.search(img)
    except RuntimeError as e:
        assert "HOSTED_SEARCH_URL" in str(e)
