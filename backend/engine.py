"""Deterministic three-valued rules engine. Eligibility decisions never use AI."""
import datetime, json, math, os, pathlib, re, sqlite3

DATA = pathlib.Path(__file__).parent / "data"
load = lambda name: json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
FACTS, SCHEMES, REMARKS, CASES = load("facts"), load("schemes"), load("remarks"), load("regression")
BY_ID = {s["id"]: s for s in SCHEMES}
OPS = {
    "eq": lambda a, b: a == b, "gte": lambda a, b: a >= b, "lte": lambda a, b: a <= b,
    "lt": lambda a, b: a < b, "between": lambda a, b: b[0] <= a <= b[1], "in": lambda a, b: a in b,
}


def clean_facts(raw):
    """Keep only known facts with the right type. Anything else stays unknown."""
    out = {}
    for key, value in (raw or {}).items():
        spec = FACTS.get(key)
        if not spec:
            continue
        kind = spec["type"]
        if kind == "bool" and isinstance(value, bool):
            out[key] = value
        elif kind == "number" and type(value) in (int, float) and math.isfinite(value) and value >= 0:
            out[key] = value
        elif kind == "select" and isinstance(value, str) and value in spec["options"]:
            out[key] = value
    return out


AUDIENCE_OF = {"Farmer": "farmer", "Student": "student", "Entrepreneur": "founder", "Retired": "senior",
               "Salaried": "general", "Unemployed": "general"}


def user_audiences(facts):
    """Which audiences the person belongs to, or None while their occupation is unknown (nothing is hidden then)."""
    occupation = (facts or {}).get("occupation")
    if occupation not in AUDIENCE_OF:
        return None
    audiences = {AUDIENCE_OF[occupation]}
    age = facts.get("age")
    if type(age) in (int, float) and age >= 60:
        audiences.add("senior")
    return audiences


def relevant(scheme, facts):
    """A scheme is relevant when its audience list overlaps the person's. Unknown occupation hides nothing."""
    audiences, wanted = user_audiences(facts), scheme.get("audience")
    return True if audiences is None or not wanted else bool(audiences & set(wanted))


def hide_irrelevant(results, facts):
    """Turn results for schemes outside the person's audience into 'not_applicable' (the existing hidden state)."""
    out = []
    for r in results:
        if r["outcome"] != "not_applicable" and not relevant(BY_ID[r["scheme"]], facts):
            r = {**r, "trace": [], "outcome": "not_applicable", "met": 0, "total": 0, "hidden_reason": "audience"}
        out.append(r)
    return out


def _branch(conds, facts):
    results = []
    for c in conds:
        used = facts.get(c["fact"])
        results.append("UNKNOWN" if used is None else "TRUE" if OPS[c["op"]](used, c["value"]) else "FALSE")
    return "FALSE" if "FALSE" in results else "UNKNOWN" if "UNKNOWN" in results else "TRUE"


def _any_of(rule, facts):
    """Three-valued OR over AND-ed branches: any TRUE branch wins, otherwise any UNKNOWN keeps it open."""
    branches = [_branch(b, facts) for b in rule["value"]["branches"]]
    result = "TRUE" if "TRUE" in branches else "UNKNOWN" if "UNKNOWN" in branches else "FALSE"
    names = dict.fromkeys(c["fact"] for b in rule["value"]["branches"] for c in b)
    used = ", ".join(f"{k}={facts[k]}" for k in names if facts.get(k) is not None) or None
    return result, used


def any_of_missing(rule, facts):
    """Facts still unknown inside branches that could make an any_of rule true."""
    return list(dict.fromkeys(c["fact"] for b in rule["value"]["branches"]
                              if _branch(b, facts) == "UNKNOWN" for c in b if facts.get(c["fact"]) is None))


def evaluate(scheme, facts, jurisdiction=None):
    requested = jurisdiction if isinstance(jurisdiction, dict) else {}
    scheme_jurisdiction = scheme.get("jurisdiction", {})
    if requested.get("country") and requested["country"] != scheme_jurisdiction.get("country"):
        return {"scheme": scheme["id"], "name": scheme["name"], "version": scheme["ver"], "source": scheme["source"],
                "review": scheme["review"], "note": scheme["note"], "jurisdiction": scheme_jurisdiction,
                "trace": [], "outcome": "not_applicable", "met": 0, "total": 0}
    region = requested.get("region") or facts.get("state")
    if scheme_jurisdiction.get("level") == "state" and region and region != scheme_jurisdiction.get("region"):
        return {"scheme": scheme["id"], "name": scheme["name"], "version": scheme["ver"],
                "source": scheme["source"], "review": scheme["review"], "note": scheme["note"],
                "jurisdiction": scheme_jurisdiction, "trace": [], "outcome": "not_applicable", "met": 0, "total": 0}
    trace = []
    for rule in scheme["rules"]:
        used = facts.get(rule["fact"])
        if rule["op"] == "any_of":
            result, used = _any_of(rule, facts)
            trace.append({**rule, "used": used, "result": result})
            continue
        if rule["op"] == "conditional_lte":
            value = rule["value"]
            education = facts.get(value["fact"])
            result = ("UNKNOWN" if used is None else "TRUE" if used <= value["threshold"] else
                      "UNKNOWN" if education is None else "TRUE" if education is value["required"] else "FALSE")
        elif rule["op"] == "conditional_required":
            evidence = facts.get(rule["value"]["evidence_fact"])
            result = ("UNKNOWN" if used is None else "TRUE" if used is False else
                      "UNKNOWN" if evidence is None else "TRUE" if evidence is rule["value"]["required"] else "FALSE")
        else:
            result = "UNKNOWN" if used is None else "TRUE" if OPS[rule["op"]](used, rule["value"]) else "FALSE"
        trace.append({**rule, "used": used, "result": result})
    results = [t["result"] for t in trace]
    outcome = "not" if "FALSE" in results else "unknown" if "UNKNOWN" in results else "eligible"
    return {"scheme": scheme["id"], "name": scheme["name"], "version": scheme["ver"], "source": scheme["source"],
            "review": scheme["review"], "note": scheme["note"], "jurisdiction": scheme_jurisdiction, "trace": trace, "outcome": outcome,
            "met": results.count("TRUE"), "total": len(results)}


def next_question(facts, jurisdiction=None):
    count = {}
    for scheme in SCHEMES:
        if not relevant(scheme, facts):
            continue
        ev = evaluate(scheme, facts, jurisdiction)
        if ev["outcome"] == "unknown":
            missing = []
            for row in ev["trace"]:
                if row["result"] != "UNKNOWN":
                    continue
                rule = next(r for r in scheme["rules"] if r["id"] == row["id"])
                fact = rule["fact"]
                if rule["op"] == "any_of":
                    missing += any_of_missing(rule, facts)
                    continue
                if rule["op"] == "conditional_lte" and facts.get(fact) is not None and facts[fact] > rule["value"]["threshold"]:
                    fact = rule["value"]["fact"]
                elif rule["op"] == "conditional_required" and facts.get(fact) is True:
                    fact = rule["value"]["evidence_fact"]
                missing.append(fact)
            for fact in dict.fromkeys(missing):
                count[fact] = count.get(fact, 0) + 1
    if not count:
        return None
    fact = max(count, key=count.get)
    return {"fact": fact, "question": FACTS[fact]["q"], "helps": count[fact]}


def freshness(scheme, today=None):
    today = today or datetime.date.today()
    try:
        checked = datetime.date.fromisoformat(scheme["retrieved"])
        age = (today - checked).days
    except (KeyError, ValueError):
        age = None
    if scheme.get("review") != "reviewed":
        status = "pending_review"
    elif age is None or age > scheme.get("freshness_days", 365):
        status = "stale"
    else:
        status = "current"
    return {"scheme": scheme["id"], "status": status, "checked": scheme.get("retrieved"), "age_days": age,
            "freshness_days": scheme.get("freshness_days", 365), "source": scheme.get("source")}


def pathway(scheme, facts, jurisdiction=None):
    """Return evidence gaps and a clearly-labelled hypothetical for the one supported action."""
    ev = evaluate(scheme, facts, jurisdiction)
    actionable = set(scheme.get("actionable_facts", []))
    items = []
    hypothetical_facts = dict(facts)
    changed = []
    for row in ev["trace"]:
        if row["result"] == "TRUE":
            continue
        rule = next(r for r in scheme["rules"] if r["id"] == row["id"])
        needed = rule["fact"]
        target = None
        if rule["op"] == "any_of":
            gaps = any_of_missing(rule, facts)
            if gaps:
                needed = gaps[0]
            kind = "provide" if row["result"] == "UNKNOWN" else "fixed"
            items.append({**row, "kind": kind, "needed_fact": needed, "question": FACTS[needed]["q"]})
            continue
        if rule["op"] == "conditional_lte" and row["used"] is not None and row["used"] > rule["value"]["threshold"] and facts.get(rule["value"]["fact"]) is None:
            needed, target = rule["value"]["fact"], rule["value"]["required"]
        elif rule["op"] == "conditional_required" and row["used"] is True and facts.get(rule["value"]["evidence_fact"]) is None:
            needed, target = rule["value"]["evidence_fact"], rule["value"]["required"]
        elif rule["op"] == "conditional_required" and row["used"] is None:
            target = None
        elif rule["op"] == "eq": target = rule["value"]
        elif rule["op"] == "gte": target = rule["value"]
        elif rule["op"] == "lte": target = rule["value"]
        elif rule["op"] == "between": target = rule["value"][0]
        elif rule["op"] == "in": target = rule["value"][0]
        kind = "provide" if row["result"] == "UNKNOWN" else "act" if row["fact"] in actionable else "fixed"
        item = {**row, "kind": kind, "needed_fact": needed, "question": FACTS[needed]["q"]}
        items.append(item)
        if kind == "act":
            hypothetical_facts[row["fact"]] = rule["value"]
            changed.append(row["fact"])
        elif kind == "provide" and target is not None and needed not in hypothetical_facts:
            hypothetical_facts[needed] = target
            changed.append(needed)
    hypothetical = evaluate(scheme, hypothetical_facts, jurisdiction) if changed else None
    return {"scheme": scheme["id"], "outcome": ev["outcome"], "items": items,
            "minimal_requirements": list(dict.fromkeys(i["needed_fact"] for i in items)),
            "hypothetical": ({"outcome": hypothetical["outcome"], "changed_facts": changed,
                              "complete": hypothetical["outcome"] == "eligible"}
                             if hypothetical else None)}


def verify_claim(text, ev, scheme=None):
    """Block text that promises approval, contradicts the trace, or introduces new figures."""
    s = text.lower()
    if re.search(r"guarantee[ds]?|will be approved|certain to|definitely (get|receive)|you are guaranteed|garantiza(?:do|da|r)?|aprobaci[oó]n (?:est[aá] )?garantizada|garantiert|zugesichert|gegarandeerd|zeker goedgekeurd|गारंटी|निश्चित रूप से (?:पात्र|लाभ)|पक्का स्वीकृत", s):
        return {"verdict": "blocked", "why": "No rule can promise approval. The authority decides."}
    if scheme:
        allowed = set(re.findall(r"\d+", json.dumps(scheme, ensure_ascii=False).replace(",", "")))
        allowed |= {str(t["used"]) for t in ev["trace"] if t["used"] is not None}
        extra = [n for n in re.findall(r"\d+", s.replace(",", "")) if n not in allowed]
        if extra:
            return {"verdict": "blocked", "why": f"Figure {extra[0]} is not in the rule record."}
    neg = r"not (currently )?eligible|ineligible|(?:do|does) not meet|don't meet|fail(?:s)? to meet|won'?t be able to|will not be able to|not able to (?:apply|claim|join|receive)|unable to (?:apply|claim|join|receive)|out of reach|(do|does) not qualify|don't qualify|cannot apply|no elegible|no cumple los requisitos|niet in aanmerking|komt niet in aanmerking|niet geschikt|no elegível|nie kwalifiziert|पात्र नहीं|अपात्र|योग्य नहीं"
    pos = r"\b(?:able to (?:claim|apply|join|receive)|can (?:claim|apply)|meets? (?:all )?the (?:requirements|conditions)|eligible|qualify|qualifies|elegible|cumple los requisitos|in aanmerking|geschikt)\b|पात्र(?:ता)?(?: हैं| है| होंगे)?|योग्य"
    negative = bool(re.search(neg, s))
    positive = bool(re.search(pos, s))
    # Mixed polarity can be a double negative or an ambiguous paraphrase. Never infer a decision from it.
    if re.search(r"not (?:ineligible|not eligible)|no es cierto que .*no sea elegible|niet niet in aanmerking|niet ongeschikt", s):
        return {"verdict": "unclear", "why": "The claim contains conflicting eligibility wording."}
    undecided = bool(re.search(r"too early to say|can'?t say (?:yet|either way)|not enough information|undecided|unknown|cannot (yet )?(tell|be decided|determine)|more information|sin determinar|más información|onbekend|meer informatie|niet vastgesteld", s))
    if undecided:
        ok = ev["outcome"] == "unknown"
    elif negative or positive:
        ok = ev["outcome"] == ("not" if negative else "eligible")
    else:
        return {"verdict": "unclear", "why": "This claim is outside what the proof trace can check."}
    return {"verdict": "supported" if ok else "blocked",
            "why": f"Engine outcome: {ev['outcome']}, {ev['met']} of {ev['total']} conditions met."}


def decode(remark):
    s = remark.lower()
    return [r for r in REMARKS if any(k in s for k in r["keys"])]


def reviewed_cases(db_path=None):
    path = db_path or os.getenv("DB_PATH", "reports.db")
    if not pathlib.Path(path).exists():
        return []
    try:
        with sqlite3.connect(path) as con:
            rows = con.execute("SELECT id,scheme,facts,note,expect FROM reports WHERE status='confirmed' AND expect IS NOT NULL ORDER BY id").fetchall()
        return [{"id": f"RG-R{r[0]:03}", "scheme": r[1], "facts": json.loads(r[2]), "note": f"Reviewed report {r[0]}: {r[3]}", "expect": r[4]} for r in rows]
    except (sqlite3.Error, ValueError):
        return []


def run_suite(cases=None, schemes=None, include_reviewed=True):
    schemes = schemes or BY_ID
    if cases is None:
        cases = CASES + (reviewed_cases() if include_reviewed else [])
    out = []
    for c in cases:
        got = evaluate(schemes[c["scheme"]], c["facts"])["outcome"]
        out.append({**c, "got": got, "pass": got == c["expect"]})
    return out


def mutated_suite():
    schemes = json.loads(json.dumps(BY_ID))
    for scheme in schemes.values():
        for rule in scheme["rules"]:
            if rule["op"] == "lte":
                rule["op"] = "lt"
    return run_suite(schemes=schemes)
