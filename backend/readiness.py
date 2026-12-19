"""Scheme-specific readiness audit over user-confirmed document fields."""


def audit(scheme, profile_facts, document_facts, confirmed):
    checks = []
    for requirement in scheme.get("documents", []):
        key = requirement["id"]
        when = requirement.get("when_fact")
        if when and profile_facts.get(when) is False:
            checks.append({**requirement, "status": "TRUE", "value": None, "detail": "This document is not required for the stated application stage."})
            continue
        if when and profile_facts.get(when) is None:
            checks.append({**requirement, "status": "UNKNOWN", "value": None, "detail": "Confirm whether this application stage requires the document."})
            continue
        if key not in document_facts:
            status, detail = "UNKNOWN", "Document evidence was not supplied."
        elif key not in confirmed:
            status, detail = "UNKNOWN", "Review and confirm the extracted value first."
        elif key in profile_facts and profile_facts[key] != document_facts[key]:
            status, detail = "FALSE", "Document value conflicts with the profile. Confirm the correct record."
        else:
            status, detail = "TRUE", "Required document value is present and user-confirmed. Authenticity is not verified."
        checks.append({**requirement, "status": status, "value": document_facts.get(key), "detail": detail})
    readiness = "needs_attention" if any(c["status"] == "FALSE" for c in checks) else "unknown" if any(c["status"] == "UNKNOWN" for c in checks) else "ready"
    return {"scheme": scheme["id"], "rule_version": scheme["ver"], "readiness": readiness, "checks": checks,
            "disclaimer": "Visible or user-confirmed fields do not prove document authenticity or guarantee government acceptance."}
