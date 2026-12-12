"""Smoke test: the app imports, boots with no API keys, and serves its pages.

No external service is called: every integration is unconfigured here, which is
exactly the path that must keep working.
"""
import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Must be set before main is imported: it reads config at import time.
os.environ.setdefault("OUTPUT_DIR", tempfile.mkdtemp(prefix="wisp-test-"))
os.environ.setdefault("VOICE_ENABLED", "false")

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app) as c:
        yield c


@pytest.mark.parametrize("path", ["/", "/landing", "/app"])
def test_pages(client, path):
    r = client.get(path)
    assert r.status_code == 200
    assert "Wisp" in r.text


@pytest.mark.parametrize("path", [
    "/fonts/inter-400.woff2",
    "/vendor/three.min.js",
    "/vendor/GLTFLoader.js",
    "/vendor/STLLoader.js",
])
def test_static_assets(client, path):
    assert client.get(path).status_code == 200


@pytest.mark.parametrize("path", [
    "/api/health", "/api/state", "/api/models",
    "/api/engineer/status", "/api/usb/status",
])
def test_read_endpoints(client, path):
    assert client.get(path).status_code == 200


def test_health_reports_unconfigured_keys(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert "api_keys" in body
