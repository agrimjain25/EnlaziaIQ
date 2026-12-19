from backend import story_parser as sp


def test_test1_text_reads_every_stated_fact_and_labels_the_citizenship_inference():
    r = sp.parse_story_detailed("I am 52 years old. I am a farmer in Maharashtra, although my son is a student. "
                                "Our family income is Rs. 2,40,000. I do not pay income tax.")
    assert r["facts"] == {"age": 52, "state": "Maharashtra", "indian_citizen": True, "occupation": "Farmer",
                          "income": 240000, "income_tax": False}
    assert r["inferred"]["indian_citizen"] == {"label": "Maharashtra", "kind": "inferred"}
    assert r["name"] == ""


def test_stated_foreign_citizenship_beats_residence():
    for text in ("I am a Nepali citizen living in Delhi. I am a student.", "I hold a US passport and live in Pune."):
        r = sp.parse_story_detailed(text)
        assert r["facts"]["indian_citizen"] is False and r["inferred"]["indian_citizen"]["kind"] == "stated"
    assert sp.parse_story("My wife is a Nepali citizen. I am a farmer in Goa.")["indian_citizen"] is True


def test_unclear_citizenship_is_left_unknown():
    for text in ("I am an OCI holder studying in Dehradun.", "I am a student in Kathmandu.", "I am a student."):
        assert "indian_citizen" not in sp.parse_story(text)


def test_relatives_and_income_kinds():
    assert sp.parse_story("I am a student in Pune, my father is a farmer.")["occupation"] == "Student"
    assert sp.parse_story("My own income is 1 lakh but family income is 5 lakh.")["income"] == 500000
    d = sp.parse_story_detailed("My income is 20000 per month.")
    assert "income" not in d["facts"] and "family income" in d["notes"]["income"]


def test_name_gender_and_enrich_over_an_llm_result():
    d = sp.parse_story_detailed("My name is Suresh Kumar and I am a 70 year old retired woman in Chennai.")
    assert d["name"] == "Suresh Kumar" and d["facts"]["gender"] == "Female" and d["facts"]["state"] == "Tamil Nadu"
    facts, inferred = sp.enrich("I am a Nepali citizen living in Delhi.", {"indian_citizen": True, "state": "Delhi"})
    assert facts["indian_citizen"] is False and inferred["indian_citizen"]["kind"] == "stated"
    facts, inferred = sp.enrich("I live in Pune.", {})
    assert facts["indian_citizen"] is True and inferred["indian_citizen"]["label"] == "Pune"
    facts, _ = sp.enrich("I am a student.", {})
    assert "indian_citizen" not in facts
