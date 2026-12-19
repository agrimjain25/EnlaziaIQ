"""Randomised parity test: the Python engine and the browser JS engine must agree on every rule result.

Generates seeded random profiles (missing, valid, boundary and junk values), cleans them with the server's
clean_facts, then compares per-rule results and the final outcome for every scheme in both engines.
Needs Node.js. Run: python -m backend.parity [--profiles 3000] [--seed 7]
"""
import json, pathlib, random, subprocess, sys
from backend import engine

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = ("const D=require('./frontend/js/data.js'),E=require('./frontend/js/engine.js');"
      "let raw='';process.stdin.on('data',c=>raw+=c).on('end',()=>{const P=JSON.parse(raw);"
      "console.log(JSON.stringify(P.map(f=>D.SCHEMES.map(s=>{const e=E.evaluate(s,f);return [e.outcome,e.trace.map(t=>t.result)]}))))})")


def _numbers():
    nums = {0, 1, 17, 18, 59, 60, 100000, 450000}
    for scheme in engine.SCHEMES:
        for rule in scheme["rules"]:
            v = rule["value"]
            for x in (v if isinstance(v, list) else [v.get("threshold")] if isinstance(v, dict) else [v]):
                if type(x) in (int, float) and not isinstance(x, bool):
                    nums |= {x - 1, x, x + 1}
    return sorted(n for n in nums if n >= 0)


def profiles(count=3000, seed=7):
    rng, nums, out = random.Random(seed), _numbers(), []
    junk = [None, "", "yes", -5, float("nan"), [], {}, "Atlantis", 3.5e9, True, False, 0]
    for _ in range(count):
        raw = {}
        for key, spec in engine.FACTS.items():
            roll = rng.random()
            if roll < 0.35:
                continue
            if roll < 0.9:
                raw[key] = (rng.choice([True, False]) if spec["type"] == "bool" else
                            rng.choice(spec["options"]) if spec["type"] == "select" else rng.choice(nums))
            else:
                raw[key] = rng.choice(junk)
        out.append(engine.clean_facts(raw))
    return out


def compare(count=3000, seed=7):
    facts = profiles(count, seed)
    run = subprocess.run(["node", "-e", JS], input=json.dumps(facts), capture_output=True, text=True, cwd=ROOT, timeout=120)
    if run.returncode:
        raise RuntimeError("node failed: " + run.stderr[:300])
    js = json.loads(run.stdout)
    mismatches = []
    for profile, js_rows in zip(facts, js):
        for scheme, (js_outcome, js_trace) in zip(engine.SCHEMES, js_rows):
            ev = engine.evaluate(scheme, profile)
            py_trace = [t["result"] for t in ev["trace"]]
            if ev["outcome"] != js_outcome or py_trace != js_trace:
                mismatches.append({"scheme": scheme["id"], "facts": profile, "python": ev["outcome"], "js": js_outcome})
    return {"profiles": len(facts), "scheme_evaluations": len(facts) * len(engine.SCHEMES),
            "mismatches": len(mismatches), "examples": mismatches[:3], "seed": seed}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    count = int(argv[argv.index("--profiles") + 1]) if "--profiles" in argv else 3000
    seed = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else 7
    report = compare(count, seed)
    print(f"{report['scheme_evaluations']} evaluations ({report['profiles']} profiles x {len(engine.SCHEMES)} schemes): "
          f"{report['mismatches']} mismatch(es) between Python and JS engines (seed {seed})")
    for m in report["examples"]:
        print("  ", m)
    return 1 if report["mismatches"] else 0


if __name__ == "__main__":
    sys.exit(main())
