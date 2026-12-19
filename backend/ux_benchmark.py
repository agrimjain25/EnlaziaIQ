"""Simulated user-experience metrics: how many questions the planner asks and how fast a result appears.

Synthetic personas answer every question the planner asks. This measures planner efficiency (questions to
reach a decision on every scheme versus asking all facts), not real users. A real usability study is separate.
Run: python -m backend.ux_benchmark [--write benchmarks/ux-report.json]
"""
import json, pathlib, sys, time
from backend import engine

PERSONAS = {
    "farmer": {"age": 45, "state": "Maharashtra", "occupation": "Farmer", "income": 250000, "bank": True, "income_tax": False,
               "land_record": True, "land_2019": True, "govt_service": False, "public_office": False, "professional": False,
               "top20": False, "regular_course": False, "other_scholarship": False, "new_enterprise": False, "project_cost": 0,
               "manufacturing": False, "education8": True, "girl_child_cutoff": False, "ration_card": "Other",
               "family_planning": False, "family_planning_required": False, "family_composition_eligible": False},
    "student": {"age": 20, "state": "Karnataka", "occupation": "Student", "income": 180000, "bank": True, "income_tax": False,
                "land_record": False, "land_2019": False, "govt_service": False, "public_office": False, "professional": False,
                "top20": True, "regular_course": True, "other_scholarship": False, "new_enterprise": False, "project_cost": 0,
                "manufacturing": False, "education8": True, "girl_child_cutoff": False, "ration_card": "Other",
                "family_planning": False, "family_planning_required": False, "family_composition_eligible": False},
    "senior": {"age": 72, "state": "Tamil Nadu", "occupation": "Retired", "income": 90000, "bank": True, "income_tax": False,
               "land_record": False, "land_2019": False, "govt_service": False, "public_office": False, "professional": False,
               "top20": False, "regular_course": False, "other_scholarship": False, "new_enterprise": False, "project_cost": 0,
               "manufacturing": False, "education8": False, "girl_child_cutoff": False, "ration_card": "Other",
               "family_planning": False, "family_planning_required": False, "family_composition_eligible": False},
    "founder": {"age": 31, "state": "Delhi", "occupation": "Entrepreneur", "income": 600000, "bank": True, "income_tax": False,
                "land_record": False, "land_2019": False, "govt_service": False, "public_office": False, "professional": False,
                "top20": False, "regular_course": False, "other_scholarship": False, "new_enterprise": True, "project_cost": 4000000,
                "manufacturing": True, "education8": True, "girl_child_cutoff": False, "ration_card": "Other",
                "family_planning": False, "family_planning_required": False, "family_composition_eligible": False},
    "mother_in_maharashtra": {"age": 29, "state": "Maharashtra", "occupation": "Unemployed", "income": 80000, "bank": True,
                              "income_tax": False, "land_record": False, "land_2019": False, "govt_service": False,
                              "public_office": False, "professional": False, "top20": False, "regular_course": False,
                              "other_scholarship": False, "new_enterprise": False, "project_cost": 0, "manufacturing": False,
                              "education8": True, "girl_child_cutoff": True, "ration_card": "Yellow", "family_planning": True,
                              "family_planning_required": False, "family_composition_eligible": True},
}


def simulate(knowledge):
    facts, asked, t0, repeated = {}, [], time.perf_counter(), None
    while len(asked) <= len(engine.FACTS):
        q = engine.next_question(facts)
        if not q or q["fact"] not in knowledge:
            break
        if q["fact"] in facts:  # the planner asked for something already answered
            repeated = q["fact"]
            break
        asked.append(q["fact"])
        facts[q["fact"]] = knowledge[q["fact"]]
    ms = (time.perf_counter() - t0) * 1000
    outcomes = {s["id"]: engine.evaluate(s, facts)["outcome"] for s in engine.SCHEMES}
    return {"questions_asked": len(asked), "all_facts": len(engine.FACTS), "asked": asked,
            "undecided_schemes": [k for k, v in outcomes.items() if v == "unknown"], "outcomes": outcomes,
            "planner_repeated_question": repeated,
            "planner_and_engine_ms": round(ms, 3)}


def run():
    rows = {name: simulate(k) for name, k in PERSONAS.items()}
    qs = [r["questions_asked"] for r in rows.values()]
    return {"kind": "simulated personas, not real users", "personas": rows,
            "average_questions": round(sum(qs) / len(qs), 1), "max_questions": max(qs), "facts_in_library": len(engine.FACTS)}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    report = run()
    for name, r in report["personas"].items():
        print(f"{name:24} {r['questions_asked']:>2}/{r['all_facts']} questions, undecided schemes: {r['undecided_schemes'] or 'none'}, {r['planner_and_engine_ms']} ms"
              + (f"  [planner re-asked '{r['planner_repeated_question']}']" if r['planner_repeated_question'] else ""))
    print(f"average {report['average_questions']} questions (simulated)")
    if "--write" in argv:
        path = pathlib.Path(argv[argv.index("--write") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
