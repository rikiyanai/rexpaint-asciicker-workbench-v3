"""Hosted XPEdit must keep each browser's sessions private to that browser."""

from __future__ import annotations

import json

import pytest

from pipeline_v2.app import create_app
from pipeline_v2.visitor import COOKIE_NAME, OWNER_FIELD

HTTPS = "https://localhost"


def _post(client, path: str, payload: dict):
    return client.post(path, data=json.dumps(payload), content_type="application/json")


def _create_blank(client) -> str:
    resp = _post(
        client,
        "/api/workbench/create-blank-session",
        {"template_set_key": "player_native_idle_only", "action_key": "idle"},
    )
    assert resp.status_code == 201, resp.get_json()
    return resp.get_json()["session_id"]


def _listed_ids(client) -> set[str]:
    resp = client.get("/api/workbench/browse/list")
    assert resp.status_code == 200
    return {item["session_id"] for item in resp.get_json()["sessions"]}


@pytest.fixture
def isolated_app(monkeypatch):
    monkeypatch.setenv("WORKBENCH_VISITOR_ISOLATION", "1")
    app = create_app()
    app.config["TESTING"] = True
    return app


def _browser(app):
    return app.test_client()


def test_visitor_cookie_is_private_and_stable(isolated_app):
    browser = _browser(isolated_app)
    first = browser.get("/api/workbench/browse/list", base_url=HTTPS)
    set_cookie = first.headers.get("Set-Cookie", "")
    assert set_cookie.startswith(f"{COOKIE_NAME}=")
    assert "HttpOnly" in set_cookie
    assert "Secure" in set_cookie
    assert "SameSite=Lax" in set_cookie
    second = browser.get("/api/workbench/browse/list", base_url=HTTPS)
    assert "Set-Cookie" not in second.headers


def test_other_browser_cannot_see_or_change_a_session(isolated_app):
    alice = _browser(isolated_app)
    bob = _browser(isolated_app)
    alice.get("/healthz", base_url=HTTPS)
    bob.get("/healthz", base_url=HTTPS)
    for c in (alice, bob):
        c.environ_base["wsgi.url_scheme"] = "https"

    session_a = _create_blank(alice)
    assert session_a in _listed_ids(alice)
    assert session_a not in _listed_ids(bob)

    for path, payload in (
        ("/api/workbench/load-session", {"session_id": session_a}),
        ("/api/workbench/browse/rename", {"session_id": session_a, "name": "taken"}),
        ("/api/workbench/browse/duplicate", {"session_id": session_a}),
        ("/api/workbench/browse/delete", {"session_id": session_a}),
        ("/api/workbench/export-xp", {"session_id": session_a}),
    ):
        resp = _post(bob, path, payload)
        assert resp.status_code == 404, (path, resp.get_json())

    renamed = _post(alice, "/api/workbench/browse/rename", {"session_id": session_a, "name": "Mine"})
    assert renamed.status_code == 200
    assert renamed.get_json()["name"] == "Mine"

    session_b = _create_blank(bob)
    assert session_b in _listed_ids(bob)
    assert session_b not in _listed_ids(alice)
    assert session_a in _listed_ids(alice)


def test_session_files_record_their_owner(isolated_app):
    from pipeline_v2.service import _session_path
    from pipeline_v2.storage import load_json

    alice = _browser(isolated_app)
    alice.environ_base["wsgi.url_scheme"] = "https"
    session_a = _create_blank(alice)
    with isolated_app.test_request_context():
        stored = load_json(_session_path(session_a))
    assert stored.get(OWNER_FIELD)


@pytest.mark.parametrize("bad_id", ["../../config/upstream_sprite_catalog", "a/b", "..", "x.y"])
def test_path_like_session_ids_are_rejected(client, bad_id):
    for path in ("/api/workbench/browse/delete", "/api/workbench/browse/rename", "/api/workbench/load-session"):
        resp = _post(client, path, {"session_id": bad_id, "name": "n"})
        assert resp.status_code == 400, (path, bad_id, resp.get_json())
        assert resp.get_json()["code"] == "invalid_session_id"


def test_isolation_off_keeps_shared_local_behavior(client):
    session_a = _create_blank(client)
    other = client.application.test_client()
    assert session_a in _listed_ids(other)
