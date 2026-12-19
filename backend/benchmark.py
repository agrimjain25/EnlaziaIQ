"""Repeatable synthetic contract benchmark; not a claim of real-world eligibility accuracy."""
import json, pathlib
from backend import engine, readiness

BASE = {
    "pmkisan": {"land_record":True,"land_2019":True,"income_tax":False,"govt_service":False,"public_office":False,"professional":False,"bank":True,"state":"Maharashtra"},
    "csss": {"occupation":"Student","top20":True,"regular_course":True,"other_scholarship":False,"income":180000,"state":"Karnataka"},
    "vayvandana": {"age":72,"state":"Tamil Nadu"},
    "apy": {"age":30,"bank":True,"income_tax":False,"indian_citizen":True,"state":"Delhi"},
    "pmegp": {"age":31,"new_enterprise":True,"manufacturing":True,"project_cost":4000000,"education8":True,"state":"Delhi"},
    "lek_ladki": {"state":"Maharashtra","girl_child_cutoff":True,"ration_card":"Yellow","income":80000,"bank":True,"family_composition_eligible":True,"family_planning_required":False},
}

BASE.update({
 "pmfby": {
  "occupation": "Farmer",
  "notified_crop": True,
  "land_status": "Tenant",
  "bank": True
 },
 "kcc": {
  "occupation": "Farmer",
  "age": 75,
  "land_status": "Owner",
  "bank": True,
  "loan_defaulter": False
 },
 "kusum": {
  "occupation": "Farmer",
  "land_record": True,
  "pump_status": "Diesel pump"
 },
 "pmkmy": {
  "age": 40,
  "land_record": True,
  "land_hectares": 2,
  "social_security_member": False,
  "income_tax": False,
  "govt_service": False,
  "bank": True
 },
 "aif": {
  "occupation": "Farmer",
  "agri_infra_project": True,
  "loan_amount": 20000000
 },
 "sc_pms": {
  "social_category": "SC",
  "income": 250000,
  "study_level": "Degree or higher (non-technical)",
  "other_scholarship": False,
  "indian_citizen": True
 },
 "yasasvi": {
  "social_category": "OBC",
  "income": 250000,
  "study_level": "Class 9",
  "indian_citizen": True
 },
 "pragati": {
  "gender": "Female",
  "study_level": "AICTE technical degree or diploma",
  "income": 800000
 },
 "nmmss": {
  "study_level": "Class 9",
  "education8": True,
  "prev_marks_pct": 55,
  "income": 350000
 },
 "vidyalaxmi": {
  "admitted_top_institution": True,
  "other_scholarship": False,
  "income": 800000,
  "indian_citizen": True
 },
 "ignoaps": {
  "age": 60,
  "bpl": True,
  "indian_citizen": True
 },
 "rvy": {
  "age": 61,
  "bpl": True,
  "age_related_impairment": True
 },
 "scss": {
  "age": 58,
  "retired_superannuation": True,
  "indian_citizen": True
 },
 "annapurna": {
  "age": 65,
  "bpl": True,
  "receives_pension": False
 },
 "pmsby": {
  "age": 70,
  "bank": True
 },
 "mudra": {
  "indian_citizen": True,
  "age": 18,
  "nonfarm_business": True,
  "loan_amount": 2000000,
  "loan_defaulter": False,
  "repaid_tarun_loan": True
 },
 "standup": {
  "age": 30,
  "gender": "Female",
  "new_enterprise": True,
  "loan_amount": 1000000,
  "loan_defaulter": False
 },
 "cgtmse": {
  "msme_registered": True,
  "loan_amount": 50000000,
  "loan_defaulter": False
 },
 "pmfme": {
  "food_processing": True,
  "new_enterprise": False,
  "age": 18,
  "bank": True
 },
 "sisfs": {
  "dpiit_recognised": True,
  "years_incorporated": 2,
  "prior_govt_funding_over_10L": False
 }
})


def violate(cond):
    """A value that makes one simple condition FALSE."""
    fact, op, value = cond["fact"], cond["op"], cond["value"]
    if op == "eq":
        return (not value) if isinstance(value, bool) else next((x for x in engine.FACTS[fact].get("options", []) if x != value), "__other__")
    if op == "gte": return value - 1
    if op == "lte": return value + 1
    if op == "between": return value[0] - 1
    if op == "in": return next((x for x in engine.FACTS[fact].get("options", []) if x not in value), "__other__")
    return None


def satisfy(cond):
    """A value that makes one simple condition TRUE."""
    op, value = cond["op"], cond["value"]
    return value[0] if op in ("between", "in") else value


def any_of_violation(rule, base):
    """Make every branch of an any_of rule FALSE (the first condition of each branch is broken)."""
    bad = dict(base)
    for branch in rule["value"]["branches"]:
        bad[branch[0]["fact"]] = violate(branch[0])
    return bad


def any_of_branch_pass(branch, base):
    good = dict(base)
    for cond in branch:
        good[cond["fact"]] = satisfy(cond)
    return good


def make_cases():
    cases=[]
    for scheme in engine.SCHEMES:
        base=BASE[scheme["id"]]
        cases.append({"scheme":scheme["id"],"facts":dict(base),"expect":"eligible","kind":"baseline"})
        for rule in scheme["rules"]:
            bad=dict(base)
            fact=rule["fact"]
            op=rule["op"]
            if op=="eq": bad[fact]=not rule["value"] if isinstance(rule["value"],bool) else next((x for x in engine.FACTS[fact].get("options",[]) if x!=rule["value"]),"__other__")
            elif op=="gte": bad[fact]=rule["value"]-1
            elif op=="lte": bad[fact]=rule["value"]+1
            elif op=="between": bad[fact]=rule["value"][0]-1
            elif op=="in": bad[fact]="Other"
            elif op=="conditional_lte": bad[rule["value"]["fact"]]=not rule["value"]["required"]
            elif op=="conditional_required": bad[fact]=True; bad[rule["value"]["evidence_fact"]]=False
            elif op=="any_of": bad=any_of_violation(rule,base)
            expected = "not_applicable" if scheme.get("jurisdiction",{}).get("level")=="state" and fact=="state" else "not"
            cases.append({"scheme":scheme["id"],"facts":bad,"expect":expected,"kind":"single-rule violation"})
            missing=dict(base)
            missing.pop(fact,None)
            if op=="conditional_lte" and base.get(fact,0)>rule["value"]["threshold"]:
                missing.pop(rule["value"]["fact"],None)
            if op=="conditional_required": missing.pop(fact,None)
            cases.append({"scheme":scheme["id"],"facts":missing,"expect":"unknown","kind":"missing evidence"})
    return cases


def summarize(rows):
    n=len(rows); correct=sum(r["pass"] for r in rows)
    return {"cases":n,"correct":correct,"contract_conformance_percent":round(100*correct/n,2) if n else 0,
            "false_eligible":sum(r["expect"]!="eligible" and r["got"]=="eligible" for r in rows),
            "false_ineligible":sum(r["expect"]=="eligible" and r["got"]=="not" for r in rows)}


def run():
    eligibility=engine.run_suite(make_cases(),include_reviewed=False)
    doc_rows=[]
    for scheme in engine.SCHEMES:
        facts=BASE[scheme["id"]]
        docs={d["id"]:facts[d["id"]] for d in scheme.get("documents",[]) if d["id"] in facts}
        required={d["id"] for d in scheme.get("documents",[])}
        good=readiness.audit(scheme,facts,docs,required)
        doc_rows.append({"expect":"ready","got":good["readiness"]})
        missing=readiness.audit(scheme,facts,{},set())
        doc_rows.append({"expect":"unknown","got":missing["readiness"]})
        if docs:
            first=next(iter(docs)); wrong=dict(docs); wrong[first]="__mismatch__"
            defect=readiness.audit(scheme,facts,wrong,required)
            doc_rows.append({"expect":"needs_attention","got":defect["readiness"]})
    document={"cases":len(doc_rows),"correct":sum(r["expect"]==r["got"] for r in doc_rows),
              "contract_conformance_percent":round(100*sum(r["expect"]==r["got"] for r in doc_rows)/len(doc_rows),2),
              "labels":"synthetic visible-field checks; no OCR/authenticity claim"}
    elig_summary=summarize(eligibility)
    elig_summary["non_applicable_cases"]=sum(r["expect"]=="not_applicable" for r in eligibility)
    result={"kind":"synthetic contract benchmark","not_real_world_accuracy":True,
            "eligibility":elig_summary,"document_readiness":document,
            "regression_gate":summarize(engine.run_suite(include_reviewed=False)),
            "limitations":["Gold outcomes are synthetic rule-contract labels.","No government application outcomes or population sample is represented.","Gemini extraction and general-purpose LLM comparison require an API key and separate reviewed labels."]}
    out=pathlib.Path(__file__).resolve().parent.parent/"benchmarks"/"last-report.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
    return 0 if all(r["pass"] for r in eligibility) and document["cases"]==document["correct"] else 1


if __name__=="__main__":
    raise SystemExit(run())
