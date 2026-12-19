"""Extended regression cases generated from rule semantics (every rule: pass, violation, boundary, missing).

Expected outcomes follow the meaning of each operator (for example "at most" includes the limit), not
the engine's output, so a defective engine fails them. They are rule-contract regression cases, NOT
evidence of real-world accuracy. Output file: backend/data/regression_extended.json
Run: python -m backend.boundary --write      (regenerate)    python -m backend.boundary --check (verify file is current)
"""
import json, pathlib, sys
from backend import engine
from backend.benchmark import BASE, any_of_branch_pass, any_of_violation

OUT = pathlib.Path(__file__).parent / "data" / "regression_extended.json"


def _state_scope(scheme, fact):
    return scheme.get("jurisdiction", {}).get("level") == "state" and fact == "state"


def generate():
    cases, seen = [], set()

    def add(scheme, facts, expect, note):
        key = (scheme["id"], json.dumps(facts, sort_keys=True))
        if key in seen:
            return
        seen.add(key)
        cases.append({"id": f"RG-X{len(cases) + 1:03}", "scheme": scheme["id"], "note": note, "facts": facts, "expect": expect})

    for scheme in engine.SCHEMES:
        base = BASE[scheme["id"]]
        add(scheme, dict(base), "eligible", "All conditions met")
        for rule in scheme["rules"]:
            fact, op, value, rid = rule["fact"], rule["op"], rule["value"], rule["id"]
            spec = engine.FACTS[fact]
            tag = f"{scheme['id']}.{rid}"
            miss = dict(base)
            if op == "conditional_required":
                miss.pop(fact, None)
            else:
                miss.pop(fact, None)
            add(scheme, miss, "unknown", f"{tag}: required fact missing")
            bad = dict(base)
            expect_bad = "not_applicable" if _state_scope(scheme, fact) else "not"
            if op == "eq":
                if isinstance(value, bool):
                    bad[fact] = not value
                else:
                    alt = next((x for x in spec.get("options", []) if x != value), None)
                    if alt is None:
                        continue
                    bad[fact] = alt
                add(scheme, bad, expect_bad, f"{tag}: condition violated")
            elif op == "gte":
                add(scheme, {**base, fact: value}, "eligible", f"{tag}: at the minimum qualifies")
                add(scheme, {**base, fact: value - 1}, "not", f"{tag}: just below the minimum fails")
            elif op == "lte":
                add(scheme, {**base, fact: value}, "eligible", f"{tag}: at the limit qualifies")
                add(scheme, {**base, fact: value + 1}, "not", f"{tag}: just above the limit fails")
            elif op == "between":
                add(scheme, {**base, fact: value[0]}, "eligible", f"{tag}: lower bound qualifies")
                add(scheme, {**base, fact: value[1]}, "eligible", f"{tag}: upper bound qualifies")
                add(scheme, {**base, fact: value[0] - 1}, "not", f"{tag}: below the range fails")
                add(scheme, {**base, fact: value[1] + 1}, "not", f"{tag}: above the range fails")
            elif op == "in":
                other = next((x for x in spec.get("options", []) if x not in value), None)
                if other is not None:
                    add(scheme, {**base, fact: other}, "not", f"{tag}: value outside the allowed list fails")
                for allowed in value:
                    add(scheme, {**base, fact: allowed}, "eligible", f"{tag}: {allowed} is allowed")
            elif op == "conditional_lte":
                need = value["required"]
                over = {**base, fact: value["threshold"] + 1}
                add(scheme, {**base, fact: value["threshold"], value["fact"]: not need}, "eligible", f"{tag}: at the threshold needs no extra evidence")
                add(scheme, {**over, value["fact"]: need}, "eligible", f"{tag}: above the threshold passes with the required evidence")
                add(scheme, {**over, value["fact"]: not need}, "not", f"{tag}: above the threshold fails without the evidence")
                unk = dict(over)
                unk.pop(value["fact"], None)
                add(scheme, unk, "unknown", f"{tag}: above the threshold, evidence not stated")
            elif op == "any_of":
                for n, branch in enumerate(value["branches"], 1):
                    add(scheme, any_of_branch_pass(branch, base), "eligible", f"{tag}: branch {n} alone is enough")
                add(scheme, any_of_violation(rule, base), "not", f"{tag}: every branch violated fails")
            elif op == "conditional_required":
                ev, need = value["evidence_fact"], value["required"]
                add(scheme, {**base, fact: False}, "eligible", f"{tag}: not triggered, no evidence needed")
                add(scheme, {**base, fact: True, ev: need}, "eligible", f"{tag}: triggered and evidence present")
                add(scheme, {**base, fact: True, ev: not need}, "not", f"{tag}: triggered without the evidence fails")
                unk = {**base, fact: True}
                unk.pop(ev, None)
                add(scheme, unk, "unknown", f"{tag}: triggered, evidence not stated")
    return cases


def load():
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    cases = generate()
    if "--write" in argv:
        OUT.write_text(json.dumps(cases, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {len(cases)} cases to {OUT}")
        return 0
    if "--check" in argv:
        if load() != cases:
            print("regression_extended.json is out of date: run python -m backend.boundary --write")
            return 1
        print(f"regression_extended.json is current ({len(cases)} cases)")
        return 0
    print(json.dumps(cases[:3], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
