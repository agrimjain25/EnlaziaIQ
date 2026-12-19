"""Compares the first-gate verifier (engine.verify_claim) with the deep verifier on two claim sets.

1. The existing hand-written set in backend.verifier_benchmark (this is the set the first gate was developed against).
2. benchmarks/claims_heldout.json, written by hand before the deep verifier was run on it and never used to tune it.
'Passed' means verdict == 'supported'. Run: python -m backend.verifier_deep_benchmark [--write benchmarks/verifier-deep-report.json]
Synthetic measurements; not real-world accuracy.
"""
import json, pathlib, sys
from backend import engine, verifier_benchmark as vb, verifier_deep

HERE = pathlib.Path(__file__).resolve().parent.parent / "benchmarks"


def score(rows):
    stop = [r for r in rows if r["want"] != "supported"]
    allow = [r for r in rows if r["want"] == "supported"]
    return {"claims": len(rows), "correct": sum(r["ok"] for r in rows),
            "supported_allowed": f"{sum(r['ok'] for r in allow)}/{len(allow)}",
            "unsupported_stopped": f"{sum(r['ok'] for r in stop)}/{len(stop)}",
            "unsupported_wrongly_passed": sum(r["got"] == "supported" for r in stop),
            "supported_wrongly_blocked": sum(r["got"] == "blocked" for r in allow)}


def both(text, scheme, ev, facts):
    return {"first_gate": engine.verify_claim(text, ev, scheme)["verdict"], "deep": verifier_deep.verify_deep(text, ev, scheme, facts)["verdict"]}


def existing():
    rows = {"first_gate": [], "deep": []}
    for outcome, (sid, facts) in vb.PROFILES.items():
        scheme, facts = engine.BY_ID[sid], engine.clean_facts(facts)
        ev = engine.evaluate(scheme, facts)
        for intent, kind, text in vb.CLAIMS:
            want = vb.expected(intent, outcome)
            want = "supported" if want == "supported" else "unclear" if want == "unclear" else "not_supported"
            for layer, got in both(text, scheme, ev, facts).items():
                ok = got == "unclear" if want == "unclear" else (got == "supported") == (want == "supported")
                rows[layer].append({"text": text, "got": got, "want": want, "ok": ok, "kind": kind})
    return rows


def heldout():
    data = json.loads((HERE / "claims_heldout.json").read_text(encoding="utf-8"))
    rows = {"first_gate": [], "deep": []}
    for c in data["claims"]:
        p = data["profiles"][c["profile"]]
        scheme, facts = engine.BY_ID[p["scheme"]], engine.clean_facts(p["facts"])
        ev = engine.evaluate(scheme, facts)
        for layer, got in both(c["claim"], scheme, ev, facts).items():
            ok = (got == "supported") == (c["expect"] == "supported")
            rows[layer].append({"text": c["claim"], "got": got, "want": c["expect"], "ok": ok})
    return rows


def run():
    out = {"not_real_world_accuracy": True}
    for name, rows in (("existing_set", existing()), ("heldout_set", heldout())):
        out[name] = {layer: score(r) for layer, r in rows.items()}
        out[name]["deep_misses"] = [{k: r[k] for k in ("text", "got", "want")} for r in rows["deep"] if not r["ok"]]
    return out


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    report = run()
    for name in ("existing_set", "heldout_set"):
        for layer in ("first_gate", "deep"):
            s = report[name][layer]
            print(f"{name:13} {layer:10}: {s['correct']}/{s['claims']} correct, supported allowed {s['supported_allowed']}, "
                  f"unsupported stopped {s['unsupported_stopped']}, wrongly passed {s['unsupported_wrongly_passed']}, wrongly blocked {s['supported_wrongly_blocked']}")
        for m in report[name]["deep_misses"]:
            print("   deep miss:", m)
    if "--write" in argv:
        path = pathlib.Path(argv[argv.index("--write") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
