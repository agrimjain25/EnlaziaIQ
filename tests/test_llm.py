"""The model is replaced by a stand-in, so this checks our handling, not Gemini's behaviour."""
import io, json, urllib.request
from backend import engine, llm


def fake(monkeypatch, text):
    seen = {}
    def urlopen(req, timeout):
        seen["url"], seen["body"] = req.full_url, json.loads(req.data)
        return io.BytesIO(json.dumps({"candidates": [{"content": {"parts": [{"text": text}]}}]}).encode())
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    return seen


def test_extraction_is_type_checked(monkeypatch):
    seen = fake(monkeypatch, '{"age": 40, "bank": "yes", "invented": 1}')
    assert engine.clean_facts(llm.extract_facts("I am 40")) == {"age": 40}
    assert seen["url"].endswith(":generateContent") and "k" not in seen["url"]


def test_verifier_catches_wrong_model_text(monkeypatch):
    fake(monkeypatch, "You are eligible.")
    scheme = engine.BY_ID["apy"]
    ev = engine.evaluate(scheme, {})
    assert engine.verify_claim(llm.explain(ev), ev, scheme)["verdict"] == "blocked"


def test_benchmark_labels_are_schema_checked(monkeypatch):
    seen=fake(monkeypatch, '{"outcome":"unknown","rationale":"income is missing"}')
    result=llm.assess_eligibility({},engine.BY_ID["csss"],include_rule_context=True)
    assert result["outcome"]=="unknown" and result["rationale"]
    assert seen["body"]["generationConfig"]["responseSchema"]["properties"]["outcome"]["enum"]==["eligible","not","unknown"]
    assert "rules" in seen["body"]["contents"][0]["parts"][0]["text"]
