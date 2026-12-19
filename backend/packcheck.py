"""Rule-pack validator and regression-coverage report.

Additive tooling: it reads the same JSON data the engine uses and never changes it.
Run: python -m backend.packcheck [--strict-coverage]
Errors (malformed packs) exit 1. Coverage gaps are reported; they only fail with --strict-coverage.
"""
import datetime, re, sys
from backend import engine

SIMPLE_OPS = {"eq", "gte", "lte", "lt", "between", "in"}
COND_OPS = {"conditional_lte", "conditional_required", "any_of"}
REVIEW = {"pending", "reviewed"}
LEVELS = {"national", "state"}
AUDIENCES = {"farmer", "student", "senior", "founder", "general"}


def _num(x):
    return type(x) in (int, float) and not isinstance(x, bool)


def _check_value(rule, facts, add):
    fact, op, value = rule["fact"], rule["op"], rule["value"]
    spec = facts[fact]
    kind = spec["type"]
    rid = rule["id"]
    if op == "eq":
        ok = (kind == "bool" and isinstance(value, bool)) or (kind == "number" and _num(value)) or \
             (kind == "select" and value in spec.get("options", []))
        if not ok:
            add("error", f"{rid}: eq value {value!r} does not fit fact '{fact}' ({kind})")
    elif op in ("gte", "lte", "lt"):
        if kind != "number" or not _num(value):
            add("error", f"{rid}: {op} needs a number fact and a numeric value")
    elif op == "between":
        if kind != "number" or not (isinstance(value, list) and len(value) == 2 and all(_num(v) for v in value) and value[0] <= value[1]):
            add("error", f"{rid}: between needs a number fact and [low, high] with low <= high")
    elif op == "in":
        if kind != "select" or not (isinstance(value, list) and value and all(v in spec.get("options", []) for v in value)):
            add("error", f"{rid}: in needs a select fact and a non-empty list of its options")
    elif op == "any_of":
        branches = value.get("branches") if isinstance(value, dict) else None
        if not (isinstance(branches, list) and branches and all(isinstance(b, list) and b for b in branches)):
            add("error", f"{rid}: any_of needs {{branches: [[condition, ...], ...]}}")
            return
        for branch in branches:
            for cond in branch:
                if not isinstance(cond, dict) or cond.get("fact") not in facts or cond.get("op") not in SIMPLE_OPS or "value" not in cond:
                    add("error", f"{rid}: any_of condition {cond!r} needs a known fact, a simple operator and a value")
                    continue
                _check_value({"id": rid, "fact": cond["fact"], "op": cond["op"], "value": cond["value"]}, facts, add)
    elif op == "conditional_lte":
        ok = kind == "number" and isinstance(value, dict) and value.get("fact") in facts and _num(value.get("threshold")) \
            and isinstance(value.get("required"), bool) and facts[value["fact"]]["type"] == "bool"
        if not ok:
            add("error", f"{rid}: conditional_lte needs {{fact (bool), threshold, required}}")
    elif op == "conditional_required":
        ok = kind == "bool" and isinstance(value, dict) and value.get("evidence_fact") in facts and isinstance(value.get("required"), bool) \
            and facts[value["evidence_fact"]]["type"] == "bool"
        if not ok:
            add("error", f"{rid}: conditional_required needs {{evidence_fact (bool), required}}")


def validate_pack(scheme, facts=None):
    """Return a list of {'level','msg'} findings for one scheme record."""
    facts = facts or engine.FACTS
    out = []
    sid = scheme.get("id", "?")
    add = lambda level, msg: out.append({"level": level, "scheme": sid, "msg": msg})
    for key in ("id", "name", "cat", "ver", "source", "note", "retrieved", "review", "jurisdiction", "rules", "documents"):
        if key not in scheme:
            add("error", f"missing field '{key}'")
    if out:
        return out
    if not re.fullmatch(r"[a-z][a-z0-9_]*", scheme["id"]):
        add("error", "id must be lowercase letters, digits and underscores")
    if not str(scheme["source"]).startswith("https://"):
        add("error", "source must be an https URL to an official document")
    try:
        datetime.date.fromisoformat(scheme["retrieved"])
    except (TypeError, ValueError):
        add("error", "retrieved must be an ISO date (YYYY-MM-DD)")
    if scheme["review"] not in REVIEW:
        add("error", "review must be 'pending' or 'reviewed'")
    j = scheme["jurisdiction"]
    if not isinstance(j, dict) or not re.fullmatch(r"[A-Z]{2}", str(j.get("country", ""))) or j.get("level") not in LEVELS:
        add("error", "jurisdiction needs a 2-letter country code and level national|state")
    elif j["level"] == "state" and not j.get("region"):
        add("error", "state-level packs must name a region")
    elif j["level"] == "national" and j.get("region"):
        add("error", "national packs must not name a region")
    if not scheme["rules"]:
        add("error", "a pack needs at least one rule")
    seen = set()
    for rule in scheme["rules"]:
        rid = rule.get("id", "?")
        for key in ("id", "fact", "op", "value", "text", "clause"):
            if key not in rule or rule[key] in ("", None) and key != "value":
                add("error", f"rule {rid}: missing '{key}'")
        if rule.get("id") in seen:
            add("error", f"duplicate rule id {rid}")
        seen.add(rule.get("id"))
        if rule.get("fact") not in facts:
            add("error", f"rule {rid}: unknown fact '{rule.get('fact')}'")
            continue
        if rule.get("op") not in SIMPLE_OPS | COND_OPS:
            add("error", f"rule {rid}: unknown operator '{rule.get('op')}'")
            continue
        if "value" in rule:
            _check_value(rule, facts, add)
    for doc in scheme["documents"]:
        if doc.get("id") not in facts:
            add("error", f"document '{doc.get('id')}' does not map to a known fact")
        if not isinstance(doc.get("required"), bool) or not doc.get("label"):
            add("error", f"document '{doc.get('id')}' needs a label and a boolean 'required'")
    audience = scheme.get("audience")
    if audience is not None and not (isinstance(audience, list) and audience and all(a in AUDIENCES for a in audience)):
        add("error", f"audience must be a non-empty list drawn from {sorted(AUDIENCES)}")
    for fact in scheme.get("actionable_facts", []):
        if fact not in facts:
            add("error", f"actionable fact '{fact}' is unknown")
    if scheme["review"] == "pending":
        add("warning", "review is pending: do not present results as an official determination")
    return out


def validate_all(schemes=None, facts=None):
    schemes = schemes if schemes is not None else engine.SCHEMES
    findings, ids = [], set()
    for scheme in schemes:
        findings += validate_pack(scheme, facts)
        if scheme.get("id") in ids:
            findings.append({"level": "error", "scheme": scheme.get("id"), "msg": "duplicate scheme id"})
        ids.add(scheme.get("id"))
    return findings


def coverage(cases=None, schemes=None):
    """For each rule: is there a case that makes it TRUE and one that makes it FALSE?"""
    cases = cases if cases is not None else engine.CASES
    schemes = {s["id"]: s for s in (schemes if schemes is not None else engine.SCHEMES)}
    seen = {}
    for case in cases:
        scheme = schemes[case["scheme"]]
        ev = engine.evaluate(scheme, case["facts"])
        if ev["outcome"] == "not_applicable":
            # A state-scoped rule is "violated" by living outside that state.
            for rule in scheme["rules"]:
                if rule["fact"] == "state" and scheme.get("jurisdiction", {}).get("level") == "state":
                    seen.setdefault((scheme["id"], rule["id"]), set()).add("FALSE")
        for row in ev["trace"]:
            seen.setdefault((scheme["id"], row["id"]), set()).add(row["result"])
    rows = []
    for scheme in schemes.values():
        for rule in scheme["rules"]:
            got = seen.get((scheme["id"], rule["id"]), set())
            rows.append({"scheme": scheme["id"], "rule": rule["id"], "true_case": "TRUE" in got,
                         "false_case": "FALSE" in got, "unknown_case": "UNKNOWN" in got})
    full = sum(r["true_case"] and r["false_case"] for r in rows)
    return {"rules": len(rows), "fully_covered": full,
            "percent": round(100 * full / len(rows), 1) if rows else 0, "rows": rows}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    findings = validate_all()
    errors = [f for f in findings if f["level"] == "error"]
    for f in findings:
        print(f"{f['level'].upper():7} {f['scheme']}: {f['msg']}")
    from backend import boundary
    cov = coverage(engine.CASES + boundary.load())
    print(f"{len(engine.SCHEMES)} packs checked, {len(errors)} error(s); regression coverage (core + extended) "
          f"{cov['fully_covered']}/{cov['rules']} rules have both a TRUE and a FALSE case ({cov['percent']}%)")
    gaps = [r for r in cov["rows"] if not (r["true_case"] and r["false_case"])]
    for r in gaps:
        print(f"  gap: {r['scheme']}.{r['rule']} true={r['true_case']} false={r['false_case']}")
    if errors or ("--strict-coverage" in argv and gaps):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
