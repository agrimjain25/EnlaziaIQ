from backend import engine, i18n, readiness


def test_conditional_lek_ladki_document_is_not_required_when_stage_does_not_require_it():
    scheme=engine.BY_ID["lek_ladki"]
    facts={"state":"Maharashtra","girl_child_cutoff":True,"family_composition_eligible":True,
           "ration_card":"Yellow","income":80000,"bank":True,"family_planning_required":False}
    docs={key:facts[key] for key in ("girl_child_cutoff","family_composition_eligible","ration_card","income","bank")}
    confirmed=list(docs)
    assert readiness.audit(scheme,facts,docs,confirmed)["readiness"]=="ready"


def test_conditional_lek_ladki_document_stays_unknown_when_required_proof_missing():
    scheme=engine.BY_ID["lek_ladki"]
    facts={"state":"Maharashtra","girl_child_cutoff":True,"family_composition_eligible":True,
           "ration_card":"Yellow","income":80000,"bank":True,"family_planning_required":True}
    docs={key:facts[key] for key in ("girl_child_cutoff","family_composition_eligible","ration_card","income","bank")}
    assert readiness.audit(scheme,facts,docs,list(docs))["readiness"]=="unknown"


def test_hindi_api_question_catalog_covers_new_facts():
    prompts=i18n.catalog_questions(engine.FACTS,"hi")
    assert prompts["family_planning_required"]["question"]
    assert prompts["project_cost"]["question"]
    assert i18n.outcome_sentence("Demo","eligible","hi")
