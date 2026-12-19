"""Prepare My Application agent: read the story, ask, re-check, cross-check a certificate, build an application pack.
Stateless (the client resends the case). Eligibility always comes from the rules engine."""
import copy, pathlib
from starlette.responses import FileResponse, JSONResponse, RedirectResponse
from starlette.concurrency import run_in_threadpool
from starlette.routing import Route
from backend import engine, llm, story_parser

MAX_QUESTIONS = 8


def read_story(text):
    try:
        return engine.clean_facts(story_parser.enrich(text, engine.clean_facts(llm.extract_facts(text)))[0]), "Gemini"
    except llm.LLMError:
        return engine.clean_facts(story_parser.parse_story(text)), "offline reader"


def shortlist(facts):
    rows = engine.hide_irrelevant([engine.evaluate(s, facts, {}) for s in engine.SCHEMES], facts)
    rows = [r for r in rows if r["outcome"] == "eligible" or (r["outcome"] == "unknown" and r["met"])]
    return sorted(rows, key=lambda r: (r["outcome"] != "eligible", -r["met"] / max(r["total"], 1)))[:6]


def ask(facts, rows, skipped):
    """Unknown facts that block shortlisted schemes, most blocking first (up to 3)."""
    count = {}
    for r in rows:
        for t in r["trace"]:
            f = t.get("fact")
            if t.get("result") == "UNKNOWN" and f in engine.FACTS and f not in facts and f not in skipped:
                count[f] = count.get(f, 0) + 1
    names = sorted(count, key=count.get, reverse=True)[:3]
    if not names and not rows:
        q = engine.next_question(facts, {})
        names = [q["fact"]] if q and q["fact"] not in skipped else []
    return [{"fact": f, "question": engine.FACTS[f]["q"], "type": engine.FACTS[f]["type"],
             "options": engine.FACTS[f].get("options"), "helps": count.get(f, 1)} for f in names]


def next_step(questions, has_document, has_eligible):
    """AI chooses among allowed actions; the rule policy (first action) is the fallback."""
    actions = [f"ask:{q['fact']}" for q in questions]
    if not has_document:
        actions.append("check_certificate")
    if has_eligible:
        actions.append("build_pack")
    if not actions:
        return {"action": "done", "why": "Nothing else is left to do.", "by": "rule policy"}
    try:
        summary = {"questions": [{"fact": q["fact"], "schemes_blocked": q["helps"]} for q in questions],
                   "certificate_checked": has_document, "has_eligible_scheme": has_eligible, "allowed": actions}
        return {**llm.choose_step(summary, actions), "by": "Gemini"}
    except llm.LLMError:
        why = (f"Answer this question: it blocks {questions[0]['helps']} scheme(s)." if questions else
               "Check your income certificate next." if actions[0] == "check_certificate" else "Review your checklist and draft letters.")
        return {"action": actions[0], "why": why, "by": "rule policy"}


def build(facts, document=None, skipped=(), asked=0):
    facts, log, conflicts = dict(facts), [], []
    document, unconfirmed = engine.clean_facts(document or {}), []
    for key, seen in document.items():
        if key not in facts:
            unconfirmed.append({"fact": key, "label": engine.FACTS[key]["label"], "document": seen})
        if key in facts and facts[key] != seen:
            conflicts.append({"fact": key, "label": engine.FACTS[key]["label"], "you_said": facts.pop(key), "document": seen})
            log.append(f"Certificate disagrees on {engine.FACTS[key]['label']}; holding it as unknown until you choose.")
    rows = shortlist(facts)
    log.append(f"Checked {len(engine.SCHEMES)} schemes; {len(rows)} worth following up.")
    blocked = set(skipped) | {c["fact"] for c in conflicts + unconfirmed}
    questions = [] if asked >= MAX_QUESTIONS else ask(facts, rows, blocked)
    step = next_step(questions, bool(document), any(r["outcome"] == "eligible" for r in rows))
    question = next((q for q in questions if step["action"] == "ask:" + q["fact"]), None)
    log.append(f"Next step chosen by {step['by']}: {step['action']}. {step['why']}")
    pack = []
    for r in rows:
        s = engine.BY_ID[r["scheme"]]
        pack.append({"scheme": r["scheme"], "name": r["name"], "value": s["value"], "outcome": r["outcome"], "source": s["source"],
                     "proof": [{"text": t["text"], "clause": t.get("clause"), "result": t["result"]} for t in r["trace"]],
                     "documents": [d["label"] for d in s.get("documents", []) if d.get("required")]})
    ready = [p for p in pack if p["outcome"] == "eligible"]
    letters, papers = [], {}
    for p in ready:
        for d in p["documents"]:
            papers.setdefault(d, []).append(p["name"])
        if not conflicts and not unconfirmed:
            letters.append({"name": p["name"], "text": (
                f"To the concerned officer,\n\nSubject: Application under {p['name']}\n\nI request consideration under this scheme. "
                "Based on the details I have given, I appear to meet these conditions:\n"
                + "".join(f"- {c['text']}\n" for c in p["proof"] if c["result"] == "TRUE")
                + "\nI will attach: " + (", ".join(p["documents"]) or "the documents you require")
                + ".\n\nPlease tell me if anything else is needed.\n\nName:\nDate:\nSignature:")})
    return {"facts": facts, "conflicts": conflicts, "unconfirmed": unconfirmed, "question": question, "step": step, "pack": pack,
            "papers": [{"paper": k, "schemes": v} for k, v in papers.items()], "letters": letters,
            "letter": letters[0]["text"] if letters else None, "log": log}


def impact(scheme_id, rule_id, value, facts):
    """Simulation only: what changes if one numeric rule changes. Nothing is saved."""
    old = engine.BY_ID[scheme_id]
    new = copy.deepcopy(old)
    rule = next(r for r in new["rules"] if r["id"] == rule_id)
    before = next(r for r in old["rules"] if r["id"] == rule_id)["value"]
    if isinstance(before, bool) or not isinstance(before, (int, float)) or type(value) not in (int, float):
        raise ValueError("Pick a single-number rule and give a number")
    rule["value"] = value
    rows = []
    points = sorted({before - 1, before, before + 1, value - 1, value, value + 1})
    for who, v in [("You", facts.get(rule["fact"]))] + [("Test profile", p) for p in points]:
        if v is None:
            continue
        base = facts
        if who != "You":  # a test profile meets every other condition, so only this rule moves the result
            base = {r["fact"]: r["value"][0] if r.get("op") in ("in", "between") else r.get("value") for r in old["rules"]}
        case = {**base, rule["fact"]: v}
        a, b = (engine.evaluate(s, case, {})["outcome"] for s in (old, new))
        rows.append({"who": who, "value": v, "before": a, "after": b, "changed": a != b})
    return {"simulated": True, "rule": rule["text"], "from": before, "to": value, "rows": rows}


async def case_route(request):
    from backend.app import limit
    limit(request, 40)
    try:
        d = await request.json()
        facts, reader = engine.clean_facts(d.get("facts") or {}), None
        if d.get("story"):
            found, reader = await run_in_threadpool(read_story, str(d["story"])[:2000])
            facts = {**found, **facts}
        out = await run_in_threadpool(build, facts, d.get("document"), [str(x) for x in d.get("skipped") or []], int(d.get("asked") or 0))
    except (ValueError, TypeError, AttributeError):
        return JSONResponse({"error": "Invalid case"}, 400)
    if reader:
        out["log"].insert(0, f"Read your story with the {reader}: {', '.join(found) or 'nothing found'}.")
    return JSONResponse(out)


async def impact_route(request):
    try:
        d = await request.json()
        return JSONResponse(impact(d["scheme"], d["rule"], d["value"], engine.clean_facts(d.get("facts") or {})))
    except (ValueError, TypeError, KeyError, StopIteration, AttributeError):
        return JSONResponse({"error": "Pick a single-number rule and give a number"}, 400)


async def page(request):
    return FileResponse(pathlib.Path(__file__).parent.parent / "frontend" / "apply.html")


async def legacy(request):
    return RedirectResponse("/apply", 301)


routes = [Route("/apply", page), Route("/case", legacy), Route("/api/case", case_route, methods=["POST"]), Route("/api/impact", impact_route, methods=["POST"])]
