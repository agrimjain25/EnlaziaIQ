"""Measured scaling behaviour of the rules engine with large synthetic rule libraries.

Generates N valid synthetic packs (checked by the pack validator), then times full-library evaluation and the
question planner. Numbers are for the machine that ran it; they say nothing about real government schemes.
Run: python -m backend.scale_benchmark [--write benchmarks/scale-report.json]
"""
import json, os, pathlib, platform, random, statistics, sys, time, tracemalloc
from backend import engine
from backend.packcheck import validate_pack

OPERABLE = ("eq", "gte", "lte", "between", "in")


def synthetic_pack(index, rng):
    rules, used = [], rng.sample(list(engine.FACTS), rng.randint(3, 7))
    for n, fact in enumerate(used, 1):
        spec = engine.FACTS[fact]
        if spec["type"] == "bool":
            op, value = "eq", rng.choice([True, False])
        elif spec["type"] == "select":
            op = rng.choice(["eq", "in"])
            value = rng.choice(spec["options"]) if op == "eq" else rng.sample(spec["options"], rng.randint(1, len(spec["options"])))
        else:
            op = rng.choice(["gte", "lte", "between"])
            lo = rng.randint(0, 60)
            value = lo * 1000 if fact != "age" else lo
            if op == "between":
                value = [value, value + rng.randint(1, 50) * (1000 if fact != "age" else 1)]
        rules.append({"id": f"R{n}", "fact": fact, "op": op, "value": value, "text": f"Synthetic condition on {fact}", "clause": f"Synthetic §{n}"})
    return {"id": f"synthetic_{index:05}", "cat": "Synthetic", "name": f"Synthetic scheme {index}", "ver": "0.0", "value": "n/a",
            "jurisdiction": {"country": "ZZ", "level": "national", "region": None}, "freshness_days": 365, "valid_from": None,
            "valid_to": None, "documents": [], "source": "https://example.org/synthetic", "note": "Synthetic load-test pack.",
            "retrieved": "2026-01-01", "review": "pending", "rules": rules}


def pctl(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(round(q * (len(values) - 1))))]


def measure(size, profiles=200, seed=11):
    rng = random.Random(seed)
    tracemalloc.start()
    packs = [synthetic_pack(i, rng) for i in range(size)]
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    invalid = sum(1 for p in packs for f in validate_pack(p) if f["level"] == "error")
    people = []
    for _ in range(profiles):
        people.append(engine.clean_facts({k: (rng.choice([True, False]) if s["type"] == "bool" else rng.choice(s["options"])
                                              if s["type"] == "select" else rng.randint(0, 600000))
                                          for k, s in engine.FACTS.items() if rng.random() < 0.6}))
    times = []
    for facts in people:
        t0 = time.perf_counter()
        for pack in packs:
            engine.evaluate(pack, facts)
        times.append((time.perf_counter() - t0) * 1000)
    saved, engine.SCHEMES = engine.SCHEMES, packs
    try:
        q_times = []
        for facts in people[:50]:
            t0 = time.perf_counter()
            engine.next_question(facts)
            q_times.append((time.perf_counter() - t0) * 1000)
    finally:
        engine.SCHEMES = saved
    return {"packs": size, "invalid_packs": invalid, "profiles": profiles,
            "evaluate_all_ms": {"p50": round(statistics.median(times), 3), "p95": round(pctl(times, .95), 3), "p99": round(pctl(times, .99), 3)},
            "per_pack_microseconds": round(statistics.median(times) * 1000 / size, 2),
            "next_question_ms_p50": round(statistics.median(q_times), 3),
            "library_json_kb": round(len(json.dumps(packs)) / 1024, 1), "build_peak_mem_mb": round(peak / 1e6, 2)}


def run(sizes=(6, 100, 500, 2000)):
    return {"kind": "synthetic engine load test", "not_real_scheme_data": True,
            "machine": {"python": platform.python_version(), "cpu_count": os.cpu_count(), "platform": platform.platform()},
            "note": "Single process, single thread, no I/O. Latency of the HTTP layer and the LLM are not included.",
            "results": [measure(n) for n in sizes]}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    report = run()
    for r in report["results"]:
        e = r["evaluate_all_ms"]
        print(f"{r['packs']:>5} packs: evaluate all p50 {e['p50']} ms / p95 {e['p95']} ms / p99 {e['p99']} ms; "
              f"next-question p50 {r['next_question_ms_p50']} ms; invalid packs {r['invalid_packs']}")
    if "--write" in argv:
        path = pathlib.Path(argv[argv.index("--write") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 1 if any(r["invalid_packs"] for r in report["results"]) else 0


if __name__ == "__main__":
    sys.exit(main())
