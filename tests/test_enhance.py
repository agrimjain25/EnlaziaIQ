"""Tests for the deep verifier and ingestion assistant (additive modules)."""
import json
import pytest

pytest.importorskip("starlette")
pytest.importorskip("httpx")
from starlette.testclient import TestClient  # noqa: E402

from backend import engine, ingest_assist, verifier_deep, verifier_deep_benchmark  # noqa: E402
from backend.app import app  # noqa: E402

client = TestClient(app)
APY = engine.BY_ID["apy"]


def ev(facts):
    facts = engine.clean_facts(facts)
    return engine.evaluate(APY, facts), facts


def test_deep_verifier_never_looser_than_first_gate():
    for facts in ({"age": 30, "bank": True, "income_tax": False, "indian_citizen": True}, {"age": 30, "bank": True, "income_tax": True}, {"age": 30}):
        e, f = ev(facts)
        for text in ("You are eligible.", "You are not eligible.", "You are guaranteed this.", "Condition P2 is met.", "We cannot tell yet."):
            if engine.verify_claim(text, e, APY)["verdict"] == "blocked":
                assert verifier_deep.verify_deep(text, e, APY, f)["verdict"] == "blocked"


def test_double_negative_is_not_passed_but_plain_negative_is():
    e, f = ev({"age": 30, "bank": True, "income_tax": False, "indian_citizen": True})
    assert verifier_deep.verify_deep("You are not ineligible for this scheme.", e, APY, f)["verdict"] != "supported"
    n, nf = ev({"age": 30, "bank": True, "income_tax": True})
    assert verifier_deep.verify_deep("You are not eligible because you pay income tax.", n, APY, nf)["verdict"] == "supported"


def test_deep_verifier_catches_wrong_fact_date_link_and_clause():
    e, f = ev({"age": 30, "bank": True, "income_tax": False, "indian_citizen": True})
    for text in ("You are 35 years old.", "Apply before 31 March 2027.", "See https://example.com/form.", "Per §9.9 you qualify."):
        assert verifier_deep.verify_deep(text, e, APY, f)["verdict"] == "blocked", text


def test_heldout_benchmark_has_no_unsupported_claim_passed():
    assert verifier_deep_benchmark.run()["heldout_set"]["deep"]["unsupported_wrongly_passed"] == 0


def test_deep_verify_endpoint_and_unknown_scheme():
    ok = client.post("/api/verify/deep", json={"scheme": "apy", "claim": "You are guaranteed to get this.", "facts": {"age": 30}})
    assert ok.status_code == 200 and ok.json()["verdict"] == "blocked"
    assert client.post("/api/verify/deep", json={"scheme": "nope", "claim": "You are eligible.", "facts": {}}).status_code == 404
    assert client.post("/api/verify/deep", json={"scheme": "apy"}).status_code == 422


def test_existing_verify_endpoint_unchanged():
    r = client.post("/api/verify", json={"scheme": "apy", "claim": "You are guaranteed to get this benefit.", "facts": {"age": 30}})
    assert r.status_code == 200 and r.json()["verdict"] == "blocked"


GUIDE = ("1.1 Applicants must be aged 18 to 40 years. 1.2 The applicant should have a bank account. "
         "1.3 The applicant should not be an income-tax payer. 1.4 A person must be a farmer in the state of Goa.")


def test_ingest_offline_keeps_only_quoted_valid_rules():
    out = ingest_assist.propose(GUIDE, use_model=False)
    facts = {r["fact"] for r in out["rules"]}
    assert {"age", "bank", "income_tax"} <= facts
    assert all(r["quote"] in GUIDE for r in out["rules"])
    assert out["status"].startswith("draft")


def test_ingest_validator_rejects_fabricated_quote_bad_fact_and_bad_value():
    assert ingest_assist.validate({"fact": "age", "op": "gte", "value": 18, "quote": "this sentence is not in the source"}, GUIDE)
    assert ingest_assist.validate({"fact": "shoe_size", "op": "eq", "value": 1, "quote": "aged 18 to 40 years"}, GUIDE)
    assert ingest_assist.validate({"fact": "bank", "op": "eq", "value": 5, "quote": "should have a bank account"}, GUIDE)
    assert ingest_assist.validate({"fact": "age", "op": "between", "value": [18, 40], "quote": "aged 18 to 40 years"}, GUIDE) is None


def test_ingest_endpoint_builds_draft_pack_without_touching_engine():
    before = len(engine.SCHEMES)
    r = client.post("/api/ingest/assist", json={"text": GUIDE, "scheme_id": "demo_scheme", "name": "Demo", "source": "https://example.gov/guide", "use_model": False})
    assert r.status_code == 200
    body = r.json()
    assert body["draft_pack"]["pack"]["review"] == "pending"
    assert len(engine.SCHEMES) == before and "demo_scheme" not in engine.BY_ID
