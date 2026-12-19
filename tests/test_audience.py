"""Audience filtering and the any_of rule type added with the Farmer / Student / Senior / Founder packs."""
from backend import engine, packcheck

SECTORS = {"farmer": "Farmer", "student": "Student", "founder": "Entrepreneur", "senior": "Retired"}


def visible(facts):
    results = engine.hide_irrelevant([engine.evaluate(s, facts) for s in engine.SCHEMES], facts)
    return [r["scheme"] for r in results if r["outcome"] != "not_applicable"]


def test_each_audience_has_exactly_six_schemes():
    for audience in SECTORS:
        assert len([s for s in engine.SCHEMES if audience in s["audience"]]) == 6


def test_a_person_sees_only_their_own_six():
    for audience, occupation in SECTORS.items():
        age = 72 if audience == "senior" else 30
        shown = visible({"occupation": occupation, "age": age})
        assert len(shown) == 6 and all(audience in engine.BY_ID[i]["audience"] for i in shown)


def test_unknown_occupation_hides_nothing_and_old_people_also_see_senior_schemes():
    assert len(visible({})) == len(engine.SCHEMES)
    farmer_70 = visible({"occupation": "Farmer", "age": 70})
    assert {"pmkisan", "ignoaps"} <= set(farmer_70) and "csss" not in farmer_70


def test_hidden_schemes_do_not_drive_the_next_question():
    q = engine.next_question({"occupation": "Student", "age": 19})
    assert q and q["fact"] not in ("land_record", "loan_amount", "bpl")


def test_any_of_is_three_valued():
    scss = engine.BY_ID["scss"]
    base = {"indian_citizen": True}
    assert engine.evaluate(scss, {**base, "age": 60})["outcome"] == "eligible"
    assert engine.evaluate(scss, {**base, "age": 57, "retired_superannuation": True})["outcome"] == "eligible"
    assert engine.evaluate(scss, {**base, "age": 57, "retired_superannuation": False})["outcome"] == "not"
    assert engine.evaluate(scss, {**base, "age": 57})["outcome"] == "unknown"


def test_blank_gender_and_category_are_never_treated_as_ineligible():
    standup = engine.BY_ID["standup"]
    facts = {"age": 30, "new_enterprise": True, "loan_amount": 2000000, "loan_defaulter": False}
    assert engine.evaluate(standup, facts)["outcome"] == "unknown"
    assert engine.evaluate(standup, {**facts, "gender": "Male", "social_category": "General"})["outcome"] == "not"
    assert engine.evaluate(standup, {**facts, "gender": "Male", "social_category": "SC"})["outcome"] == "eligible"


def test_malformed_any_of_is_rejected_by_packcheck():
    bad = {**engine.BY_ID["scss"]}
    bad["rules"] = [{**bad["rules"][0], "value": {"branches": []}}]
    assert any(f["level"] == "error" for f in packcheck.validate_pack(bad))
