"""Optional Gemini vs rule-context vs deterministic engine comparison.

Only synthetic fixtures are used. Results are meaningful as a controlled comparison
of rule-contract reasoning, not as accuracy on real applications or official rulings.
"""
import argparse, json, pathlib, time
from backend import engine, llm
from backend.benchmark import make_cases


def metrics(rows):
    valid=[r for r in rows if r["model_outcome"] in ("eligible","not","unknown")]
    n=len(valid)
    return {"cases":n,"errors":len(rows)-n,
            "contract_match_percent":round(100*sum(r["model_outcome"]==r["expected"] for r in valid)/n,2) if n else None,
            "false_eligible":sum(r["expected"]!="eligible" and r["model_outcome"]=="eligible" for r in valid),
            "false_ineligible":sum(r["expected"]=="eligible" and r["model_outcome"]=="not" for r in valid),
            "unknown_count":sum(r["model_outcome"]=="unknown" for r in valid)}


def run(limit=None, delay=0.5):
    if not llm.available():
        raise SystemExit("Set GEMINI_API_KEY in your local environment; do not put it in the repository.")
    cases=[c for c in make_cases() if c["expect"]!="not_applicable"]
    if limit:
        cases=cases[:limit]
    plain=[]; grounded=[]; details=[]
    for index,case in enumerate(cases,1):
        scheme=engine.BY_ID[case["scheme"]]
        for output,with_rules in ((plain,False),(grounded,True)):
            try:
                answer=llm.assess_eligibility(case["facts"],scheme,with_rules)
                row={"case":index,"scheme":case["scheme"],"expected":case["expect"],"model_outcome":answer["outcome"],"rationale":answer["rationale"]}
            except llm.LLMError as exc:
                row={"case":index,"scheme":case["scheme"],"expected":case["expect"],"model_outcome":"error","error":str(exc)}
            output.append(row); details.append({"arm":"rule_context" if with_rules else "plain_llm",**row})
            time.sleep(max(0,delay))
    report={"model":llm.MODEL,"dataset":"synthetic rule-contract fixtures","real_world_accuracy_claim":False,
            "fixtures":len(cases),"plain_llm":metrics(plain),"llm_with_rule_context":metrics(grounded),
            "deterministic_engine":metrics([{"expected":c["expect"],"model_outcome":engine.evaluate(engine.BY_ID[c["scheme"]],c["facts"])["outcome"]} for c in cases]),
            "details":details}
    out=pathlib.Path(__file__).resolve().parent.parent/"benchmarks"/"model-comparison.json"
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="details"},indent=2,ensure_ascii=False))
    return 1 if any(x["model_outcome"]=="error" for x in details) else 0


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--limit",type=int,default=None,help="Run a small smoke set before all synthetic cases")
    parser.add_argument("--delay",type=float,default=0.5,help="Seconds between model calls")
    args=parser.parse_args()
    raise SystemExit(run(args.limit,args.delay))
