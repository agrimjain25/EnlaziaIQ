"""HTTP tests for the additive routes. Skipped automatically when Starlette or httpx is not installed."""
import pytest

pytest.importorskip("starlette")
pytest.importorskip("httpx")
from starlette.testclient import TestClient  # noqa: E402

from backend.app import app  # noqa: E402

client = TestClient(app)


def test_quality_endpoint_reports_packs_and_coverage():
    r = client.get("/api/quality")
    assert r.status_code == 200
    body = r.json()
    assert body["regression_coverage"]["fully_covered"] == body["regression_coverage"]["rules"]
    assert not [f for f in body["pack_findings"] if f["level"] == "error"]


def test_agent_loop_endpoint_is_traced_and_deterministic_without_a_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    r = client.post("/api/agent/loop", json={"facts": {"age": 30, "bank": True, "income_tax": False, "indian_citizen": True}})
    assert r.status_code == 200
    body = r.json()
    assert body["controller"] == "fixed policy" and body["trace"][-1]["tool"] == "finish"
    assert body["verifier"]["verdict"] == "supported"


def test_agent_loop_rejects_bad_language():
    assert client.post("/api/agent/loop", json={"language": "xx"}).status_code == 422


def test_supported_locale_catalog_and_agent_loop():
    for lang in ("en", "hi", "nl", "es"):
        catalog = client.get(f"/api/catalog?lang={lang}").json()
        assert catalog["language"] == lang and catalog["localized_questions"]["age"]["question"]
        result = client.post("/api/agent/loop", json={"language": lang, "facts": {"age": 30, "bank": True, "income_tax": False, "indian_citizen": True}})
        assert result.status_code == 200 and result.json()["explanation"]


def test_deep_audit_requires_confirmed_fields_and_checks_them():
    payload = {"scheme": "csss", "document": "income", "facts": {"income": 100}, "applicant_name": "A B",
               "fields": {"issued": "2020-01-01", "authority": "Tehsildar", "signature": True, "stamp": True, "name": "A B", "income": 100}}
    assert client.post("/api/documents/deep-audit", json=payload).status_code == 400
    r = client.post("/api/documents/deep-audit", json={**payload, "confirmed": True})
    assert r.status_code == 200 and r.json()["readiness"] == "needs_attention"
    assert client.post("/api/documents/deep-audit", json={**payload, "scheme": "nope", "confirmed": True}).status_code == 404


def test_core_routes_still_work_with_extras_registered():
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/regression").json()["passed"] is True
