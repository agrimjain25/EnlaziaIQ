"""Score the engine (and optionally plain Gemini vs Gemini with rule text) on YOUR hand-labelled cases.

Cases live in benchmarks/labelled/cases.json (see the README there). Labels must come from the official text, not from this
engine's output. Prints false-eligible / false-ineligible counts and every disagreement.
Run: python -m backend.labelled_eval [--file path] [--with-gemini] [--write benchmarks/labelled-report.json]
"""
import json, pathlib, sys, time
from backend import engine, llm

DEFAULT = pathlib.Path(__file__).resolve().parent.parent / "benchmarks" / "labelled" / "cases.json"


def load(path):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    cases = [c for c in data.get("cases", []) if not c.get("example")]
    for c in cases:
        if c.get("label_status") != "reviewed" or not str(c.get("reviewer", "")).strip() or not str(c.get("source_clause", "")).strip():
            raise ValueError(f"case {c.get('id')} is not independently reviewed (requires label_status=reviewed, reviewer, source_clause)")
        if c.get("scheme") not in engine.BY_ID or c.get("expect") not in ("eligible", "not", "unknown") or not isinstance(c.get("facts"), dict):
            raise ValueError(f"invalid case {c.get('id')}")
    return cases


def metrics(rows, key):
    valid = [r for r in rows if r[key] in ("eligible", "not", "unknown")]
    n = len(valid)
    return {"cases": n, "errors": len(rows) - n,
            "correct": sum(r[key] == r["expect"] for r in valid),
            "accuracy_percent": round(100 * sum(r[key] == r["expect"] for r in valid) / n, 1) if n else None,
            "false_eligible": sum(r["expect"] != "eligible" and r[key] == "eligible" for r in valid),
            "false_ineligible": sum(r["expect"] == "eligible" and r[key] == "not" for r in valid),
            "unknown_when_decidable": sum(r["expect"] != "unknown" and r[key] == "unknown" for r in valid),
            "decided_when_unknown": sum(r["expect"] == "unknown" and r[key] != "unknown" for r in valid)}


def run(cases, with_gemini=False, delay=0.5):
    rows = []
    for c in cases:
        scheme = engine.BY_ID[c["scheme"]]
        row = {"id": c.get("id"), "scheme": c["scheme"], "expect": c["expect"], "clause": c.get("source_clause"),
               "reviewer": c.get("reviewer"),
               "engine": engine.evaluate(scheme, engine.clean_facts(c["facts"]))["outcome"]}
        if with_gemini:
            for label, ctx in (("gemini_plain", False), ("gemini_with_rules", True)):
                try:
                    row[label] = llm.assess_eligibility(c["facts"], scheme, include_rule_context=ctx)["outcome"]
                except llm.LLMError as error:
                    row[label] = f"error: {error}"
                time.sleep(delay)
        rows.append(row)
    report = {"kind": "independently reviewed hand-labelled evaluation", "cases": len(rows), "engine": metrics(rows, "engine"),
              "disagreements": [r for r in rows if r["engine"] != r["expect"]]}
    if with_gemini:
        report["gemini_plain"], report["gemini_with_rules"] = metrics(rows, "gemini_plain"), metrics(rows, "gemini_with_rules")
    return report


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    path = pathlib.Path(argv[argv.index("--file") + 1]) if "--file" in argv else DEFAULT
    if not path.exists():
        print(f"{path} not found. Copy cases.template.json to cases.json and label cases from the official text first.")
        return 2
    cases = load(path)
    if not cases:
        print("No non-example cases yet.")
        return 2
    if "--with-gemini" in argv and not llm.available():
        print("Set GEMINI_API_KEY to compare against Gemini.")
        return 2
    report = run(cases, "--with-gemini" in argv)
    for key in ("engine", "gemini_plain", "gemini_with_rules"):
        if key in report:
            m = report[key]
            print(f"{key:18}: {m['correct']}/{m['cases']} correct, false-eligible {m['false_eligible']}, false-ineligible {m['false_ineligible']}, errors {m['errors']}")
    for d in report["disagreements"]:
        print("  engine disagrees with your label:", d)
    if "--write" in argv:
        out = pathlib.Path(argv[argv.index("--write") + 1])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
