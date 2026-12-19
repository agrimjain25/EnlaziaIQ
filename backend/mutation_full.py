"""Broad mutation test: inject one defect at a time into every rule and check the regression suite catches it.

The original backend.mutation proves the gate catches one defect type (<= becomes <). This covers every rule:
operator flips, off-by-one thresholds, negated/changed values, dropped list options, flipped evidence
requirements and deleted rules. Reports the mutation score for the core suite and for the extended suite.
Run: python -m backend.mutation_full [--min-score 90] [--write benchmarks/mutation-report.json]
"""
import copy, json, pathlib, sys
from backend import boundary, engine
from backend.benchmark import make_cases


def mutants():
    """Yield (label, mutated_schemes) with exactly one defect each."""
    base = json.loads(json.dumps(engine.BY_ID))
    for sid, scheme in base.items():
        for idx, rule in enumerate(scheme["rules"]):
            fact, op, value, tag = rule["fact"], rule["op"], rule["value"], f"{sid}.{rule['id']}"

            def variant(label, **changes):
                schemes = copy.deepcopy(base)
                schemes[sid]["rules"][idx].update(changes)
                return f"{tag}: {label}", schemes

            if op == "lte":
                yield variant("<= becomes <", op="lt")
                yield variant("limit lowered by 1", value=value - 1)
                yield variant("<= becomes >=", op="gte")
            elif op == "gte":
                yield variant("minimum raised by 1", value=value + 1)
                yield variant(">= becomes <=", op="lte")
            elif op == "lt":
                yield variant("< becomes <=", op="lte")
            elif op == "eq":
                if isinstance(value, bool):
                    yield variant("required value negated", value=not value)
                else:
                    alt = next((x for x in engine.FACTS[fact].get("options", []) if x != value), None)
                    if alt is not None:
                        yield variant("required option changed", value=alt)
            elif op == "between":
                yield variant("lower bound raised", value=[value[0] + 1, value[1]])
                yield variant("upper bound lowered", value=[value[0], value[1] - 1])
            elif op == "in":
                yield variant("first allowed option dropped", value=value[1:] or ["__none__"])
            elif op == "conditional_lte":
                yield variant("threshold lowered by 1", value={**value, "threshold": value["threshold"] - 1})
                yield variant("evidence requirement flipped", value={**value, "required": not value["required"]})
            elif op == "any_of":
                for n in range(len(value["branches"])):
                    if len(value["branches"]) > 1:
                        yield variant(f"branch {n + 1} dropped", value={"branches": value["branches"][:n] + value["branches"][n + 1:]})
                first = value["branches"][0][0]
                flip = {"gte": "lte", "lte": "gte"}.get(first["op"])
                if flip:
                    branches = copy.deepcopy(value["branches"]); branches[0][0]["op"] = flip
                    yield variant(f"{first['fact']} {first['op']} becomes {flip}", value={"branches": branches})
            elif op == "conditional_required":
                yield variant("evidence requirement flipped", value={**value, "required": not value["required"]})
            schemes = copy.deepcopy(base)
            del schemes[sid]["rules"][idx]
            yield f"{tag}: rule deleted", schemes


def score(cases, label):
    survivors, total = [], 0
    for name, schemes in mutants():
        total += 1
        results = engine.run_suite(cases, schemes=schemes)
        if all(r["pass"] for r in results):
            survivors.append(name)
    killed = total - len(survivors)
    return {"suite": label, "cases": len(cases), "mutants": total, "killed": killed,
            "score_percent": round(100 * killed / total, 1) if total else 0.0, "survivors": survivors}


def run():
    core = list(engine.CASES)
    extended = core + boundary.load()
    base = engine.run_suite(extended, include_reviewed=False)
    if not base or any(not r["pass"] for r in base):
        raise SystemExit("Baseline extended suite is not green; fix that before measuring mutants")
    return {"kind": "mutation test over the regression suite", "core": score(core, f"core regression ({len(core)} hand-written cases)"),
            "extended": score(extended, "core + extended generated cases")}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    report = run()
    for key in ("core", "extended"):
        r = report[key]
        print(f"{r['suite']}: {r['killed']}/{r['mutants']} injected defects caught ({r['score_percent']}%)")
        for s in r["survivors"][:12]:
            print(f"   survived: {s}")
    if "--write" in argv:
        path = pathlib.Path(argv[argv.index("--write") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    floor = float(argv[argv.index("--min-score") + 1]) if "--min-score" in argv else 0.0
    return 1 if report["extended"]["score_percent"] < floor else 0


if __name__ == "__main__":
    sys.exit(main())
