"""Extended deployment gate: core + generated extended regression cases + reviewer-confirmed reports.

backend.gate is unchanged and still runs the core suite. This adds the rule-by-rule extended suite and the
pack validator, so a malformed pack or an under-tested rule blocks the release too.
Exit code 1 if any case fails, any pack is malformed, or any rule lacks a pass and a fail case.
"""
import sys
from backend import boundary, engine, packcheck


def run():
    cases = engine.CASES + boundary.load() + engine.reviewed_cases()
    results = engine.run_suite(cases)
    failed = [r for r in results if not r["pass"]]
    errors = [f for f in packcheck.validate_all() if f["level"] == "error"]
    cov = packcheck.coverage(engine.CASES + boundary.load())
    gaps = [r for r in cov["rows"] if not (r["true_case"] and r["false_case"])]
    stale = boundary.load() != boundary.generate()
    return results, failed, errors, gaps, stale


def main():
    results, failed, errors, gaps, stale = run()
    for r in failed:
        print(f"FAIL {r['id']} {r['note']}: expected {r['expect']}, got {r['got']}")
    for e in errors:
        print(f"PACK ERROR {e['scheme']}: {e['msg']}")
    for g in gaps:
        print(f"COVERAGE GAP {g['scheme']}.{g['rule']}")
    if stale:
        print("regression_extended.json is out of date: run python -m backend.boundary --write")
    print(f"{len(results) - len(failed)}/{len(results)} cases pass; {len(errors)} pack error(s); "
          f"{len(gaps)} coverage gap(s)")
    return 1 if failed or errors or gaps or stale or not results else 0


if __name__ == "__main__":
    sys.exit(main())
