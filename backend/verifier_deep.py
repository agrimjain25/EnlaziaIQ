"""Deeper claim verifier (second layer, adapted from an earlier EnlaziaIQ prototype; see THIRD_PARTY_NOTICES.md).

engine.verify_claim stays the first gate and is unchanged. This layer adds sentence-by-sentence checks against the proof
trace, the recorded facts, the rule source, clause references and dates, plus a guard for double negatives such as
"you are not ineligible", which the first gate cannot read. It can only make a verdict stricter, never more permissive:
a claim the first gate blocks stays blocked.
"""
import re
from backend import engine

SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
MET = re.compile(r"\b(is|are|was|were)? ?(met|satisfied|passed|fulfilled)\b|\bmeets?\b|\bsatisfies\b")
NOT_MET = re.compile(r"\bnot (been )?(met|satisfied|fulfilled|passed)\b|\bfails?\b|\bfailed\b|\bdoes(n't| not) meet\b|\bdo(n't| not) meet\b")
UNSTATED = re.compile(r"\b(not (yet )?(known|given|told|provided|stated)|unknown|missing|still needed|needs? to be (confirmed|checked))\b")
DOUBLE_NEG = re.compile(r"\b(not|n't|never)\s+(ineligible|unqualified|unable|disqualified|excluded|rejected|barred)\b|\bnot\s+un\w+\b")
DEADLINE = re.compile(r"\b(deadline|last date|closing date|closes? on|apply (by|before)|due (by|on)|opens? on)\b|\b\d{1,2}(st|nd|rd|th)? (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2}\b|\b20\d\d-\d\d-\d\d\b")
STOP = {"the", "a", "an", "of", "in", "is", "are", "to", "no", "not", "or", "and", "has", "have", "any", "at", "by", "for", "last", "year", "from", "on", "as", "be", "than", "with", "own", "name"}


def _stem(w):
    for _ in range(2):
        w = re.sub(r"(ed|es|e|s|d)$", "", w) if len(w) > 2 else w
    return w


def _words(text):
    return {_stem(w) for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP | {"condition", "rule", "requirement", "scheme", "you", "your"}}


def _amount(num, unit):
    try:
        v = float(num.replace(",", ""))
    except ValueError:
        return None
    unit = (unit or "").lower()
    return v * (1e7 if unit.startswith("crore") else 1e5 if unit.startswith("lakh") else 1)


def _rule_of(sentence, s_lower, trace):
    hits = [t for t in trace if re.search(rf"\b{re.escape(t['id'].lower())}\b", s_lower)]
    if hits:
        return hits[0]
    sw, best = _words(sentence), (0, None)
    for t in trace:
        n = len(sw & _words(t["text"]))
        if n > best[0]:
            best = (n, t)
    if best[0] >= 2:
        return best[1]
    if best[0] == 1 and re.search(r"\b(condition|requirement|criterion)\b", s_lower):
        ties = [t for t in trace if len(sw & _words(t["text"])) == 1]
        return best[1] if len(ties) == 1 else None
    return None


def check_sentence(sentence, ev, scheme, facts):
    """Returns (issues, verified). verified is True when the sentence states something that matches the recorded facts or trace."""
    s, issues, verified = sentence.lower(), [], False
    if DOUBLE_NEG.search(s):
        issues.append(("negation", "A double negative is ambiguous. State the result plainly: eligible, not eligible or undecided."))
    if DEADLINE.search(s):
        issues.append(("deadline", "No verified deadline or date is stored in the rule record."))
    allowed = {scheme["source"]} if scheme else set()
    for url in re.findall(r"https?://\S+", sentence):
        if url.rstrip(".,)") not in allowed:
            issues.append(("source", "This link is not the recorded official source."))
    if scheme:
        clauses = " ".join(t["clause"] for t in ev["trace"]).lower()
        for ref in re.findall(r"§\s?([\d.()a-z\-]+)", s):
            if ref.rstrip(".") not in clauses:
                issues.append(("clause", f"Clause §{ref} is not in the rule record."))
    m = re.search(r"(?:you are|you're|aged?(?: of)?|age is)\s*(\d{1,3})\b(?!\s*(?:lakh|%|crore))", s)
    if m and "age" in s + " aged ":
        if facts.get("age") is None:
            issues.append(("fact", "Your age was not given."))
        elif int(m.group(1)) != facts["age"]:
            issues.append(("fact", f"Your recorded age is {facts['age']:g}, not {m.group(1)}."))
        else:
            verified = True
    m = re.search(r"income[^.\d₹]{0,25}(?:₹|rs\.?\s?)?\s*([\d,]+(?:\.\d+)?)\s*(lakh|crore)?", s)
    if m and not re.search(r"limit|ceiling|at most|up to|not exceed", s):
        v = _amount(m.group(1), m.group(2))
        if facts.get("income") is None:
            issues.append(("fact", "Your income was not given."))
        elif v is not None and abs(v - facts["income"]) > 0.5 and v > 1000:
            issues.append(("fact", f"Your recorded income is {facts['income']:g}."))
        elif v is not None and abs(v - facts["income"]) <= 0.5:
            verified = True
    rule = _rule_of(sentence, s, ev["trace"])
    if rule and not DEADLINE.search(s):
        said = "not_met" if NOT_MET.search(s) else "unstated" if UNSTATED.search(s) else "met" if MET.search(s) else None
        truth = {"TRUE": "met", "FALSE": "not_met", "UNKNOWN": "unstated"}[rule["result"]]
        if said and said != truth:
            issues.append(("condition", f"Condition {rule['id']} is {rule['result']} in the proof trace."))
        elif said:
            verified = True
    return issues, verified


def verify_deep(text, ev, scheme, facts):
    first = engine.verify_claim(text, ev, scheme)
    issues = []
    if first["verdict"] == "blocked":
        issues.append({"sentence": text[:120], "check": "first_gate", "why": first["why"]})
    sentences = [x.strip() for x in SPLIT.split(text) if x.strip()]
    checkable = 0
    for sent in sentences:
        found, verified = check_sentence(sent, ev, scheme, facts)
        for check, why in found:
            issues.append({"sentence": sent, "check": check, "why": why})
        per = engine.verify_claim(sent, ev, scheme)
        if per["verdict"] == "blocked" and not any(i["sentence"] == sent for i in issues) and len(sentences) > 1:
            issues.append({"sentence": sent, "check": "outcome", "why": per["why"]})
        checkable += per["verdict"] != "unclear" or verified or bool(found)
    verdict = "blocked" if issues else "supported" if checkable or first["verdict"] == "supported" else "unclear"
    return {"verdict": verdict, "issues": issues, "sentences": len(sentences), "checkable": checkable,
            "why": issues[0]["why"] if issues else first["why"]}


def verify_reply(reply, results, facts):
    """Gate for a reply that names several programmes: each sentence is checked against the named programme's trace."""
    issues = []
    by_name = {e["name"].lower(): e for e in results}
    short = {e["name"].lower().split(" (")[0]: e for e in results}
    for sent in (x.strip() for x in SPLIT.split(reply) if x.strip()):
        low = sent.lower()
        hit = [e for n, e in {**by_name, **short}.items() if n in low]
        for e in {id(x): x for x in hit}.values():
            r = verify_deep(sent, e, engine.BY_ID[e["scheme"]], facts)
            if r["verdict"] == "blocked":
                issues += [{**i, "scheme": e["scheme"]} for i in r["issues"]]
        if not hit and (DEADLINE.search(low) or re.search(r"guarantee|will be approved|certain to", low)):
            issues.append({"sentence": sent, "check": "unsupported", "why": "Claim about dates or approval is not in the record."})
    return {"passed": not issues, "issues": issues}
