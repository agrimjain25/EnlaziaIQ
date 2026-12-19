"""Tests for the additive architecture, scalability and readiness modules. None need a network or API key."""
import copy, datetime, json, pathlib

from backend import (agent_loop, boundary, document_benchmark, engine, gate_full, ingest, mutation_full, packcheck, parity,
                     readiness_ext, scale_benchmark, ux_benchmark, verifier_benchmark)

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_every_shipped_pack_is_valid():
    assert [f for f in packcheck.validate_all() if f["level"] == "error"] == []


def test_validator_rejects_malformed_packs():
    good = copy.deepcopy(engine.BY_ID["apy"])
    cases = [("unknown fact", lambda p: p["rules"][0].update(fact="nope")),
             ("unknown operator", lambda p: p["rules"][0].update(op="almost")),
             ("bad between", lambda p: p["rules"][0].update(op="between", fact="age", value=[9, 1])),
             ("non-https source", lambda p: p.update(source="http://x")),
             ("state pack without region", lambda p: p.update(jurisdiction={"country": "IN", "level": "state", "region": None})),
             ("no rules", lambda p: p.update(rules=[])),
             ("duplicate rule id", lambda p: p["rules"].append(dict(p["rules"][0])))]
    for name, mutate in cases:
        bad = copy.deepcopy(good)
        mutate(bad)
        assert any(f["level"] == "error" for f in packcheck.validate_pack(bad)), name


def test_every_rule_has_a_passing_and_a_failing_regression_case():
    cov = packcheck.coverage(engine.CASES + boundary.load())
    assert cov["fully_covered"] == cov["rules"]


def test_extended_cases_are_current_and_green():
    assert boundary.load() == boundary.generate()
    assert all(r["pass"] for r in engine.run_suite(boundary.load(), include_reviewed=False))
    assert gate_full.main() == 0


def test_mutation_score_of_extended_suite_is_complete():
    report = mutation_full.run()
    assert report["extended"]["mutants"] >= 60
    assert report["extended"]["survivors"] == []
    assert report["core"]["score_percent"] < report["extended"]["score_percent"]


def test_python_and_js_engines_agree_on_random_profiles():
    assert parity.compare(1500, seed=3)["mismatches"] == 0


def test_new_jurisdiction_is_added_as_data_only():
    pack = json.loads((ROOT / "packs" / "examples" / "zz_synthetic_pack.json").read_text(encoding="utf-8"))["pack"]
    assert engine.evaluate(pack, {"age": 70, "income": 1, "bank": True}, {"country": "ZZ"})["outcome"] == "eligible"
    assert engine.evaluate(pack, {"age": 70, "income": 1, "bank": True}, {"country": "IN"})["outcome"] == "not_applicable"
    assert engine.evaluate(pack, {"age": 70}, {"country": "ZZ"})["outcome"] == "unknown"


def test_ingest_validates_and_refuses_bad_drafts(tmp_path=None):
    draft = {"name": "Draft Grant", "category": "Education", "benefit_summary": "n/a", "note": "x",
             "rules": [{"fact": "age", "op": "gte", "value_json": "18", "text": "Adult", "clause": "s.1"},
                       {"fact": "invented_fact", "op": "eq", "value_json": "true", "text": "?", "clause": "s.2"}], "new_facts": []}
    meta = {"id": "draft_grant", "source": "https://example.org/g", "country": "IN", "level": "national", "region": None}
    record = ingest.assemble(draft, meta)
    assert record["pack"]["review"] == "pending"
    assert any(f["level"] == "error" and "invented_fact" in f["msg"] for f in ingest.check(record))
    try:
        ingest.merge(record, write=False)
        assert False, "invalid draft must not merge"
    except ValueError:
        pass
    draft["rules"] = draft["rules"][:1]
    schemes, _ = ingest.merge(ingest.assemble(draft, meta), write=False)
    assert schemes[-1]["id"] == "draft_grant" and len(schemes) == len(engine.SCHEMES) + 1


def test_scale_benchmark_packs_are_valid_and_fast():
    r = scale_benchmark.measure(300, profiles=30)
    assert r["invalid_packs"] == 0 and r["evaluate_all_ms"]["p95"] < 250


def test_verifier_blocks_every_plain_unsupported_claim():
    plain = verifier_benchmark.run()["plain"]
    assert plain["unsupported_claims_wrongly_passed"] == 0 and plain["correct"] == plain["claims"]


def test_deep_document_audit():
    r = document_benchmark.run()
    assert r["defects_missed"] == 0 and r["clean_wrongly_flagged"] == 0
    out = readiness_ext.audit_document("csss", "income", {"issued": "2020-01-01", "authority": "Tehsildar", "signature": True, "stamp": True,
                                                          "name": "A B", "income": 5}, {"income": 5}, "A B", datetime.date(2026, 12, 5))
    assert out["readiness"] == "needs_attention" and next(c for c in out["checks"] if c["id"] == "validity")["status"] == "FALSE"
    assert readiness_ext.audit_document("apy", "age", {}, {}, None)["readiness"] == "not_configured"


def test_agent_loop_trace_and_verifier_gate():
    r = agent_loop.run_agent("", {"age": 30, "bank": True, "income_tax": False, "indian_citizen": True}, use_model=False)
    assert [t["tool"] for t in r["trace"]][-1] == "finish" and r["verifier"]["verdict"] == "supported"
    assert r["controller"] == "fixed policy" and r["steps_used"] <= agent_loop.MAX_STEPS


def test_agent_controller_cannot_skip_tools_or_override_the_engine():
    r = agent_loop.run_agent("", {"age": 30}, use_model=True, choose=lambda state, allowed: ("finish", "skip everything"))
    tools = [t["tool"] for t in r["trace"]]
    assert "explain" in tools and "verify" in tools
    assert r["results"] == [engine.evaluate(s, r["facts"], {}) for s in engine.SCHEMES]

    def broken(state, allowed):
        raise RuntimeError("model down")
    r = agent_loop.run_agent("", {"age": 30}, use_model=True, choose=broken)
    assert r["controller"] == "fixed policy" and r["explanation"]


def test_agent_never_re_asks_an_answered_fact():
    facts = {k: v for k, v in ux_benchmark.PERSONAS["founder"].items() if k != "education8"}
    facts["indian_citizen"] = True
    # The other founder packs (Mudra, Stand-Up India, CGTMSE, PMFME, Seed Fund) have their own questions.
    # Answer those so that PMEGP's Class VIII evidence is the one question left to ask.
    facts.update({"loan_amount": 4000000, "nonfarm_business": True, "loan_defaulter": False, "gender": "Male",
                  "social_category": "General", "msme_registered": True, "food_processing": False,
                  "dpiit_recognised": False, "years_incorporated": 5, "prior_govt_funding_over_10L": False})
    assert engine.next_question(facts)["fact"] == "education8"
    state = {"facts": facts, "jurisdiction": {}, "selected": engine.evaluate(engine.BY_ID["pmegp"], facts)}
    q, repaired = agent_loop._repair_question(state)
    assert q["fact"] == "education8" and repaired is False


def test_four_locales_translate_questions_and_results():
    from backend import i18n
    for lang in ("en", "hi", "nl", "es"):
        catalog = i18n.catalog_questions(engine.FACTS, lang)
        assert set(catalog) == set(engine.FACTS)
        assert catalog["age"]["question"]
        assert i18n.outcome_sentence("Example", "unknown", lang)


def test_verifier_rejects_guarantees_and_flags_double_negation():
    scheme = engine.BY_ID["apy"]
    ev = engine.evaluate(scheme, {"age": 30, "bank": True, "income_tax": False, "indian_citizen": True})
    assert engine.verify_claim("La aprobación está garantizada", ev, scheme)["verdict"] == "blocked"
    assert engine.verify_claim("सरकारी स्वीकृति की गारंटी है", ev, scheme)["verdict"] == "blocked"
    assert engine.verify_claim("You are not ineligible", ev, scheme)["verdict"] == "unclear"


def test_ux_simulation_reports_questions():
    r = ux_benchmark.run()
    assert 0 < r["average_questions"] < r["facts_in_library"]


def test_offline_story_parser_covers_four_supported_languages():
    from backend import story_parser
    samples = [
        "I am a 38 year old Indian citizen farmer in Maharashtra. Family income is 2.5 lakh. I have a bank account.",
        "मैं 38 वर्ष का भारतीय नागरिक किसान हूँ। मेरी वार्षिक आय 2.5 लाख रुपये है। मेरे पास बैंक खाता है।",
        "Ik ben 38 jaar oud, Indiaas staatsburger en boer. Gezinsinkomen: 250000 roepies. Ik heb een bankrekening.",
        "Tengo 38 años, soy ciudadano indio y agricultor. Ingreso familiar: 250000 rupias. Tengo una cuenta bancaria.",
    ]
    for story in samples:
        facts = story_parser.parse_story(story)
        assert facts["age"] == 38 and facts["indian_citizen"] is True
        assert facts["occupation"] == "Farmer" and facts["income"] == 250000 and facts["bank"] is True


def test_agent_uses_confirmable_offline_facts_without_gemini(monkeypatch):
    from backend import agent_loop, llm
    monkeypatch.setattr(llm, "available", lambda: False)
    result = agent_loop.run_agent("Tengo 38 años, soy ciudadano indio y agricultor. Ingreso familiar: 250000 rupias. Tengo una cuenta bancaria.", use_model=False)
    assert result["extraction"].startswith("Offline pattern extraction")
    assert result["facts"]["age"] == 38 and result["facts"]["indian_citizen"] is True
    assert result["facts"]["income"] == 250000 and result["facts"]["bank"] is True
    assert result["selected_scheme"] is not None and any(t["tool"] == "extract_facts" for t in result["trace"])
