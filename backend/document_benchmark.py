"""Synthetic defect benchmark for the deep document audit (PS section 10.2).

Documents are synthetic and every label is hand-written from the defect that was injected. Reports defects detected,
defects missed and clean documents wrongly flagged. Not OCR accuracy and not government acceptance.
Run: python -m backend.document_benchmark [--write benchmarks/document-report.json]
"""
import datetime, json, pathlib, sys
from backend.readiness_ext import audit_document

TODAY = datetime.date(2026, 12, 5)
PROFILE = {"income": 80000}
NAME = "Asha Patil"
CLEAN = {"issued": "2026-06-01", "authority": "Tehsildar", "signature": True, "stamp": True, "name": "Asha Patil", "income": 80000}

DOCS = [  # (label, change to the clean document, expected failing check or None for a clean document, expected readiness)
    ("clean", {}, None, "ready"),
    ("clean, authority in other case", {"authority": "revenue officer"}, None, "ready"),
    ("clean, name punctuation differs", {"name": "Asha  Patil."}, None, "ready"),
    ("clean, issued today", {"issued": "2026-12-05"}, None, "ready"),
    ("clean, exactly at the limit", {"issued": "2025-12-05"}, None, "ready"),
    ("expired by 1 day", {"issued": "2025-12-04"}, "validity", "needs_attention"),
    ("expired long ago", {"issued": "2022-01-15"}, "validity", "needs_attention"),
    ("future-dated", {"issued": "2027-01-01"}, "validity", "needs_attention"),
    ("wrong authority", {"authority": "Village Clerk"}, "authority", "needs_attention"),
    ("wrong authority 2", {"authority": "Notary"}, "authority", "needs_attention"),
    ("missing signature", {"signature": False}, "signature", "needs_attention"),
    ("missing stamp", {"stamp": False}, "stamp", "needs_attention"),
    ("name mismatch", {"name": "Asha Pawar"}, "name", "needs_attention"),
    ("name mismatch 2", {"name": "Rekha Patil"}, "name", "needs_attention"),
    ("income mismatch", {"income": 120000}, "value", "needs_attention"),
    ("income mismatch 2", {"income": 79999}, "value", "needs_attention"),
    ("issue date not read", {"issued": None}, None, "unknown"),
    ("authority not read", {"authority": None}, None, "unknown"),
    ("signature not reported", {"signature": None}, None, "unknown"),
    ("unreadable date text", {"issued": "last March"}, None, "unknown"),
]


def run(scheme="csss"):
    rows = []
    for label, change, defect, want in DOCS:
        fields = {**CLEAN, **change}
        result = audit_document(scheme, "income", fields, PROFILE, NAME, TODAY)
        failing = {c["id"] for c in result["checks"] if c["status"] == "FALSE"}
        rows.append({"doc": label, "defect": defect, "want": want, "got": result["readiness"], "failing": sorted(failing),
                     "ok": result["readiness"] == want and (defect is None or defect in failing)})
    defects = [r for r in rows if r["defect"]]
    clean = [r for r in rows if r["want"] == "ready"]
    return {"kind": "synthetic document defect benchmark", "not_ocr_accuracy": True, "documents": len(rows),
            "defects_injected": len(defects), "defects_detected": sum(r["ok"] for r in defects),
            "defects_missed": sum(not r["ok"] for r in defects), "clean_documents": len(clean),
            "clean_wrongly_flagged": sum(r["got"] != "ready" for r in clean),
            "unreadable_fields_left_unknown": f"{sum(r['ok'] for r in rows if r['want']=='unknown')}/{sum(r['want']=='unknown' for r in rows)}",
            "failures": [r for r in rows if not r["ok"]]}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    r = run()
    print(f"{r['documents']} synthetic documents: defects detected {r['defects_detected']}/{r['defects_injected']}, missed {r['defects_missed']}, "
          f"clean wrongly flagged {r['clean_wrongly_flagged']}/{r['clean_documents']}, unreadable left unknown {r['unreadable_fields_left_unknown']}")
    for f in r["failures"]:
        print("   miss:", f)
    if "--write" in argv:
        path = pathlib.Path(argv[argv.index("--write") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(r, indent=2) + "\n", encoding="utf-8")
    return 1 if r["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
