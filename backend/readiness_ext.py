"""Deep, scheme-specific document checks: validity period, issuing authority, signature, stamp, name, value.

Complements backend.readiness (which checks presence, confirmation and conflicts) without changing it.
Requirements live in backend/data/document_rules.json and are demo values marked review=pending.
Visible-field checks only: this never authenticates a document or predicts government acceptance.
"""
import datetime, json, pathlib, re

RULES = json.loads((pathlib.Path(__file__).parent / "data" / "document_rules.json").read_text(encoding="utf-8"))
DISCLAIMER = ("Visible or user-confirmed fields do not prove a document is genuine or guarantee acceptance. "
              "Document requirements are demonstration values pending review.")


def rule_for(scheme_id, document_id):
    return RULES.get(f"{scheme_id}.{document_id}")


def _norm(text):
    return re.sub(r"[^a-z]", "", str(text or "").lower())


def _check(cid, label, status, detail, fix):
    return {"id": cid, "label": label, "status": status, "detail": detail, "fix": fix}


def audit_document(scheme_id, document_id, fields, profile_facts=None, applicant_name=None, today=None):
    """Return three-valued checks for one document. Missing visible fields are UNKNOWN, never assumed fine."""
    rule = rule_for(scheme_id, document_id)
    if rule is None:
        return {"scheme": scheme_id, "document": document_id, "readiness": "not_configured", "checks": [],
                "disclaimer": DISCLAIMER}
    today = today or datetime.date.today()
    profile_facts = profile_facts or {}
    checks = []
    issued_raw = fields.get("issued")
    try:
        issued = datetime.date.fromisoformat(issued_raw) if issued_raw else None
    except (TypeError, ValueError):
        issued = None
    if issued is None:
        checks.append(_check("validity", "Issued within the validity period", "UNKNOWN", "Issue date not read or not in YYYY-MM-DD form.",
                             "Confirm the issue date printed on the document."))
    else:
        age = (today - issued).days
        ok = 0 <= age <= rule["max_age_days"]
        detail = f"Issued {age} days ago; limit {rule['max_age_days']} days." if age >= 0 else "Issue date is in the future."
        checks.append(_check("validity", "Issued within the validity period", "TRUE" if ok else "FALSE", detail,
                             "Request a fresh document." if age >= 0 else "Check the date; it cannot be later than today."))
    authority = fields.get("authority")
    accepted = rule["accepted_authorities"]
    if not authority:
        checks.append(_check("authority", "Issued by an accepted authority", "UNKNOWN", "Issuing authority not read.", "Confirm who issued it."))
    else:
        ok = _norm(authority) in {_norm(a) for a in accepted}
        checks.append(_check("authority", "Issued by an accepted authority", "TRUE" if ok else "FALSE",
                             f"Issued by {authority}; accepted: {', '.join(accepted)}.", "Obtain it from an accepted authority."))
    for key, label, needed in (("signature", "Signature visible", rule["requires_signature"]), ("stamp", "Office stamp visible", rule["requires_stamp"])):
        if not needed:
            continue
        value = fields.get(key)
        status = "UNKNOWN" if value is None else "TRUE" if value is True else "FALSE"
        checks.append(_check(key, label, status, {"UNKNOWN": "Not reported.", "TRUE": "Found.", "FALSE": "Not found."}[status],
                             f"Get the {key} added, then rescan."))
    if rule.get("name_must_match"):
        if not fields.get("name") or not applicant_name:
            checks.append(_check("name", "Name matches the applicant", "UNKNOWN", "A name is missing on the document or the profile.", "Provide both names."))
        else:
            ok = _norm(fields["name"]) == _norm(applicant_name)
            checks.append(_check("name", "Name matches the applicant", "TRUE" if ok else "FALSE",
                                 f"Document: {fields['name']}. Applicant: {applicant_name}.", "Correct whichever record is wrong."))
    fact = rule.get("value_fact")
    if fact:
        doc_value, profile_value = fields.get(fact), profile_facts.get(fact)
        if doc_value is None or profile_value is None:
            checks.append(_check("value", f"{fact.title()} agrees with the profile", "UNKNOWN", "The value is missing on the document or the profile.",
                                 "Provide both values."))
        else:
            ok = doc_value == profile_value
            checks.append(_check("value", f"{fact.title()} agrees with the profile", "TRUE" if ok else "FALSE",
                                 f"Document: {doc_value}. Profile: {profile_value}.", "Confirm which figure is correct."))
    states = [c["status"] for c in checks]
    readiness = "needs_attention" if "FALSE" in states else "unknown" if "UNKNOWN" in states else "ready"
    return {"scheme": scheme_id, "document": document_id, "readiness": readiness, "checks": checks, "disclaimer": DISCLAIMER}
