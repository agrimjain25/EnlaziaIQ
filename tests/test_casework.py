from starlette.testclient import TestClient
from backend.app import app

c = TestClient(app)


def test_case_asks_and_flags_certificate_mismatch():
    first = c.post("/api/case", json={"story": "I am a 45-year-old farmer in Maharashtra. Family income is 2 lakh."}).json()
    assert first["question"] and first["pack"]
    out = c.post("/api/case", json={"facts": first["facts"], "document": {"income": 300000}}).json()
    assert out["conflicts"][0]["fact"] == "income" and "income" not in out["facts"] and out["letter"] is None


def test_impact_is_a_simulation():
    out = c.post("/api/impact", json={"scheme": "csss", "rule": "S5", "value": 300000, "facts": {"income": 400000}}).json()
    assert out["simulated"] and out["from"] == 450000 and any(r["changed"] for r in out["rows"])


def test_bad_input():
    assert c.post("/api/impact", json={"scheme": "none"}).status_code == 400
    assert c.get("/apply").status_code == 200
    assert c.get("/case", follow_redirects=False).status_code == 301


def test_certificate_only_value_needs_confirmation():
    out = c.post("/api/case", json={"facts": {"age": 45, "occupation": "Farmer"}, "document": {"income": 300000}}).json()
    assert out["unconfirmed"][0]["fact"] == "income" and "income" not in out["facts"]


def test_model_picks_only_allowed_actions(monkeypatch):
    from backend import llm
    monkeypatch.setattr(llm, "_generate", lambda *a, **k: '{"action":"check_certificate","why":"x"}')
    case = {"facts": {"age": 45, "occupation": "Farmer"}}
    assert c.post("/api/case", json=case).json()["step"]["by"] == "Gemini"
    monkeypatch.setattr(llm, "_generate", lambda *a, **k: '{"action":"approve_all","why":"x"}')
    assert c.post("/api/case", json=case).json()["step"]["by"] == "rule policy"
