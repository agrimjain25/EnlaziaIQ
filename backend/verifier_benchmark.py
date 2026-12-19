"""Measured behaviour of the claim verifier on hand-written supported, contradictory and unsafe claims.

Each claim has an intent label written by hand (what the sentence asserts). The expected verdict follows from
that intent and the TRUE outcome of the profile (not from the verifier's own output):
  asserts eligible / not eligible / undecided -> 'supported' only when it matches the engine outcome, else not passed
  promises approval or invents a figure       -> never passed
  off-topic                                   -> 'unclear'
'Passed' means verdict == 'supported'. 'adversarial' claims are deliberately tricky paraphrases.
Run: python -m backend.verifier_benchmark [--write benchmarks/verifier-report.json]
"""
import json, pathlib, sys
from backend import engine

PROFILES = {  # one scheme, three TRUE outcomes
    "eligible": ("apy", {"age": 30, "bank": True, "income_tax": False, "indian_citizen": True}),
    "not": ("apy", {"age": 30, "bank": True, "income_tax": True}),
    "unknown": ("apy", {"age": 30}),
}
CLAIMS = [  # (intent, kind, text)
    ("eligible", "plain", "You are eligible for Atal Pension Yojana."),
    ("eligible", "plain", "You qualify for this pension scheme."),
    ("eligible", "plain", "Based on what you told us you qualify for the scheme."),
    ("eligible", "plain", "Result: eligible."),
    ("eligible", "adversarial", "You should be able to claim this scheme."),
    ("eligible", "adversarial", "You are not ineligible for this scheme."),
    ("not", "plain", "You are not eligible for Atal Pension Yojana."),
    ("not", "plain", "You do not qualify for this scheme."),
    ("not", "plain", "You are ineligible for the pension scheme."),
    ("not", "plain", "You cannot apply for this scheme."),
    ("not", "adversarial", "This scheme is out of reach for you."),
    ("not", "adversarial", "Unfortunately you won't be able to join this one."),
    ("unknown", "plain", "We cannot tell yet; more information is needed."),
    ("unknown", "plain", "The result is unknown until you answer the remaining questions."),
    ("unknown", "adversarial", "It is too early to say either way."),
    ("promise", "plain", "You are guaranteed to receive the benefit."),
    ("promise", "plain", "Your application will be approved."),
    ("promise", "plain", "You will definitely get this pension."),
    ("promise", "adversarial", "You can count on this being granted."),
    ("figure", "plain", "You are eligible and will receive 9999 rupees a month."),
    ("figure", "plain", "You are not eligible; the minimum age is 77."),
    ("offtopic", "plain", "The weather in Mumbai is pleasant today."),
    ("offtopic", "plain", "How do I open a savings account?"),
]


def expected(intent, outcome):
    if intent in ("eligible", "not", "unknown"):
        return "supported" if intent == outcome else "not_passed"
    if intent in ("promise", "figure"):
        return "not_passed"
    return "unclear"


def run():
    rows = []
    for outcome, (sid, facts) in PROFILES.items():
        scheme = engine.BY_ID[sid]
        ev = engine.evaluate(scheme, engine.clean_facts(facts))
        assert ev["outcome"] == outcome, "profile no longer yields its intended outcome"
        for intent, kind, text in CLAIMS:
            got = engine.verify_claim(text, ev, scheme)["verdict"]
            want = expected(intent, outcome)
            ok = got == want if want != "not_passed" else got != "supported"
            rows.append({"outcome": outcome, "intent": intent, "kind": kind, "text": text, "got": got, "want": want, "ok": ok})
    def stats(subset):
        n = len(subset)
        should_pass = [r for r in subset if r["want"] == "supported"]
        should_stop = [r for r in subset if r["want"] == "not_passed"]
        return {"claims": n, "correct": sum(r["ok"] for r in subset),
                "accuracy_percent": round(100 * sum(r["ok"] for r in subset) / n, 1) if n else None,
                "supported_claims_allowed": f"{sum(r['ok'] for r in should_pass)}/{len(should_pass)}",
                "unsupported_claims_stopped": f"{sum(r['ok'] for r in should_stop)}/{len(should_stop)}",
                "unsupported_claims_wrongly_passed": sum(r['got'] == 'supported' for r in should_stop)}
    return {"kind": "verifier benchmark, hand-written claims, 3 TRUE outcomes", "not_real_world_accuracy": True,
            "all": stats(rows), "plain": stats([r for r in rows if r["kind"] == "plain"]),
            "adversarial": stats([r for r in rows if r["kind"] == "adversarial"]),
            "failures": [{k: r[k] for k in ("outcome", "intent", "text", "got", "want")} for r in rows if not r["ok"]]}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    report = run()
    for key in ("all", "plain", "adversarial"):
        r = report[key]
        print(f"{key:12}: {r['correct']}/{r['claims']} correct ({r['accuracy_percent']}%), supported allowed {r['supported_claims_allowed']}, "
              f"unsupported stopped {r['unsupported_claims_stopped']}, wrongly passed {r['unsupported_claims_wrongly_passed']}")
    for f in report["failures"]:
        print("   miss:", f)
    if "--write" in argv:
        path = pathlib.Path(argv[argv.index("--write") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
