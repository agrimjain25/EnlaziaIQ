"""Deployment gate: exit code 1 if any approved regression case fails."""
import sys
from backend.engine import run_suite

results = run_suite()
failed = [r for r in results if not r["pass"]]
for r in failed:
    print(f"FAIL {r['id']} {r['note']}: expected {r['expect']}, got {r['got']}")
print(f"{len(results) - len(failed)}/{len(results)} cases pass")
sys.exit(1 if failed or not results else 0)
