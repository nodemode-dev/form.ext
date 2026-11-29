import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.main import app
from app.services import window_key

LIVE = "ws://127.0.0.1:8640/api/live"


@pytest.fixture
def stranger(home):
    return TestClient(app, base_url="http://rebound.example:8640", raise_server_exceptions=False)


def test_reads_addressed_to_another_host_name_are_refused(stranger, client):
    seen = client.get("/api/projects")
    assert seen.status_code == 200
    for path in ("/api/projects", "/api/settings", "/api/health"):
        res = stranger.get(path)
        assert res.status_code == 403
        assert "this computer" in res.json()["detail"]


def test_the_window_key_cannot_be_claimed_through_another_host_name(stranger):
    res = stranger.post("/api/window/key")
    assert res.status_code == 403
    assert window_key.KEY not in res.text


def test_a_page_from_another_site_cannot_take_the_window_key_first(outsider, monkeypatch):
    monkeypatch.setattr(window_key, "STATE", {"claimed": False, "secondClaim": False})
    res = outsider.post("/api/window/key", headers={"origin": "https://elsewhere.example"})
    assert res.status_code == 403
    assert window_key.KEY not in res.text
    assert window_key.STATE["claimed"] is False
    assert outsider.post("/api/window/key", headers={"origin": "http://localhost:5640"}).json()["key"] == window_key.KEY


def test_the_live_socket_refuses_a_page_from_another_site(outsider):
    with pytest.raises(WebSocketDisconnect) as refused:
        with outsider.websocket_connect(LIVE, headers={"origin": "https://elsewhere.example"}) as ws:
            ws.receive_json()
    assert refused.value.code == 4403


def test_the_live_socket_refuses_another_host_name(outsider):
    with pytest.raises(WebSocketDisconnect) as refused:
        with outsider.websocket_connect("ws://rebound.example:8640/api/live") as ws:
            ws.receive_json()
    assert refused.value.code == 4403


def test_the_live_socket_says_hello_to_the_window_origin(outsider):
    with outsider.websocket_connect(LIVE, headers={"origin": "http://localhost:5640"}) as ws:
        assert ws.receive_json()["name"] == "hello"
