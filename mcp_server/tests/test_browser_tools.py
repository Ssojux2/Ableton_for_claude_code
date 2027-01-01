"""browser_search index/live flow and load_browser_item forwarding (phase-3.md 7.1, 9.2)."""

import json

import pytest

pytestmark = pytest.mark.anyio

INDEX = {
    "live_version": "12.4.6",
    "generated_at": "2026-10-20T10:00:00Z",
    "roots": {},
    "items": [
        {"name": "Utility", "uri": "query:AudioFx#Utility", "root": "audio_effects", "path": ["Utility"],
         "kind": "device", "loadable": True, "folder": False, "device": True},
        {"name": "Kit-Core 808.adg", "uri": "query:Drums#Kit-Core%20808", "root": "drums",
         "path": ["Drum Rack", "Kit-Core 808.adg"], "kind": "rack", "loadable": True, "folder": False,
         "device": False},
    ],
}

LIVE_ITEMS = [
    {"name": "Electric", "uri": "query:Synths#Electric", "root": "instruments", "path": ["Electric"],
     "kind": "device", "loadable": True, "folder": False, "device": True},
    {"name": "Utility", "uri": "query:AudioFx#Utility", "root": "audio_effects", "path": ["Utility"],
     "kind": "device", "loadable": True, "folder": False, "device": True},
]


def find_handler(items=LIVE_ITEMS):
    def handler(method, params):
        assert method == "browser.find", method
        q = params["name"].lower()
        hits = [i for i in items if q in i["name"].lower()]
        return {"items": hits, "visited": 42, "exhausted": True, "ms": 3}

    return handler


@pytest.fixture
def index_file(catalog_dir):
    path = catalog_dir / "browser_index.json"
    path.write_text(json.dumps(INDEX), encoding="utf-8")
    return path


async def search(client, **args):
    result = await client.call_tool("browser_search", args)
    assert not result.is_error, result.content
    return result.structured_content


async def test_index_hit_sends_nothing(client, fake_bridge, index_file):
    fake_bridge.handler = find_handler()
    out = await search(client, query="utility")
    assert fake_bridge.requests == []
    assert out["source"] == "index"
    assert out["total"] == 1
    assert out["items"] == [{"name": "Utility", "uri": "query:AudioFx#Utility", "root": "audio_effects",
                             "path": ["Utility"], "kind": "device"}]
    assert out["index"]["items"] == 2 and out["index"]["generated_at"] == INDEX["generated_at"]
    assert isinstance(out["index"]["age_days"], float)
    assert out["index"]["file"] == "public" and "older_than_public" not in out["index"]


async def test_local_index_is_searched_instead_of_the_public_one(client, fake_bridge, index_file, local_index):
    mine = {"name": "Invented Lead.adg", "uri": "query:UserLibrary#Presets:Invented%20Lead.adg", "root": "user_library",
            "path": ["Presets", "Invented Lead.adg"], "kind": "rack", "loadable": True, "folder": False,
            "device": False}
    local_index.parent.mkdir()
    local_index.write_text(json.dumps(dict(INDEX, generated_at="2026-10-19T10:00:00Z", items=[mine])),
                           encoding="utf-8")
    out = await search(client, query="invented lead")
    assert fake_bridge.requests == []
    assert [i["root"] for i in out["items"]] == ["user_library"]
    assert out["index"]["file"] == "local" and out["index"]["older_than_public"] is True


async def test_index_miss_falls_back_to_live_once(client, fake_bridge, index_file):
    fake_bridge.handler = find_handler()
    out = await search(client, query="Electric", roots=["instruments"], limit=5)
    assert fake_bridge.requests == [{"method": "browser.find",
                                     "params": {"name": "Electric", "limit": 5, "roots": ["instruments"]}}]
    assert out["source"] == "live"
    assert [i["name"] for i in out["items"]] == ["Electric"]
    assert set(out["items"][0]) == {"name", "uri", "root", "path", "kind"}


async def test_live_true_uses_both_and_dedups(client, fake_bridge, index_file):
    fake_bridge.handler = find_handler(LIVE_ITEMS + [dict(LIVE_ITEMS[1], name="Utility Gain", uri="query:x#ug")])
    out = await search(client, query="utility", live=True)
    assert fake_bridge.methods == ["browser.find"]
    assert out["source"] == "index+live"
    assert [i["uri"] for i in out["items"]] == ["query:AudioFx#Utility", "query:x#ug"]
    assert out["total"] == 2


async def test_no_index_goes_live(client, fake_bridge):
    fake_bridge.handler = find_handler()
    out = await search(client, query="electric")
    assert fake_bridge.requests == [{"method": "browser.find", "params": {"name": "electric", "limit": 20}}]
    assert out["source"] == "live" and out["index"] is None


async def test_no_index_and_no_live_hit_is_error(client, fake_bridge):
    fake_bridge.handler = find_handler()
    result = await client.call_tool("browser_search", {"query": "wobble"})
    assert result.is_error
    text = result.content[0].text
    assert "no browser item matches 'wobble'" in text and "build_browser_index.py" in text


async def test_index_miss_on_slow_roots_skips_live(client, fake_bridge, index_file):
    fake_bridge.handler = find_handler()
    out = await search(client, query="Rhodes", roots=["sounds", "samples"])
    assert fake_bridge.requests == []
    assert out["items"] == [] and out["total"] == 0 and out["source"] == "index"


async def test_kinds_filter_applies_to_index_and_live(client, fake_bridge, index_file):
    fake_bridge.handler = find_handler()
    out = await search(client, query="kit", kinds=["rack"])
    assert fake_bridge.requests == []
    assert [i["kind"] for i in out["items"]] == ["rack"]
    out = await search(client, query="electric", kinds=["preset"], live=True)
    assert out["items"] == []


async def test_bad_root_is_refused_before_sending(client, fake_bridge):
    result = await client.call_tool("browser_search", {"query": "x", "roots": ["nowhere"]})
    assert result.is_error
    assert fake_bridge.requests == []


async def test_load_browser_item_forwards_params(client, fake_bridge):
    fake_bridge.handler = lambda m, p: {"loaded": {"path": "live_set tracks 1 devices 1", "class_name": "StereoGain"},
                                        "replaced": False, "pending": False, "devices_before": 1,
                                        "devices_after": 2, "selected_restored": True}
    result = await client.call_tool("load_browser_item", {
        "uri": "query:AudioFx#Utility", "root": "audio_effects", "name_path": ["Utility"], "track": 1,
        "device_index": 1})
    assert not result.is_error, result.content
    assert fake_bridge.requests == [{"method": "browser.load", "params": {
        "uri": "query:AudioFx#Utility", "root": "audio_effects", "name_path": ["Utility"], "track": 1,
        "device_index": 1}}]
    assert result.structured_content["loaded"]["path"] == "live_set tracks 1 devices 1"


async def test_load_browser_item_in_batch_feeds_loaded_path(client, fake_bridge):
    fake_bridge.handler = lambda m, p: {"results": [], "completed": 2, "failed_at": None}
    result = await client.call_tool("batch", {"ops": [
        {"tool": "load_browser_item", "params": {"uri": "query:Drums#Kit", "root": "drums",
                                                 "name_path": ["Drum Rack", "Kit.adg"], "track": 0}},
        {"tool": "set_device", "params": {"device": "$0.loaded.path", "params": {"Volume": {"db": -6}}}},
    ]})
    assert not result.is_error, result.content
    assert fake_bridge.requests[0]["params"]["ops"] == [
        {"method": "browser.load", "params": {"uri": "query:Drums#Kit", "root": "drums",
                                              "name_path": ["Drum Rack", "Kit.adg"], "track": 0}},
        {"method": "devices.set", "params": {"device": "$0.loaded.path", "params": {"Volume": {"db": -6}}}},
    ]


async def test_browser_search_refused_in_batch(client, fake_bridge):
    result = await client.call_tool("batch", {"ops": [{"tool": "browser_search", "params": {"query": "x"}}]})
    assert result.is_error and "browser_search" in result.content[0].text
    assert fake_bridge.requests == []
