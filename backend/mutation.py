"""Prove the regression suite rejects a controlled eligibility-rule defect."""
from backend.engine import mutated_suite, run_suite

baseline = run_suite()
mutated = mutated_suite()
failed = [case for case in mutated if not case["pass"]]
if not baseline or any(not case["pass"] for case in baseline):
    raise SystemExit("Baseline regression suite is not green")
if not failed:
    raise SystemExit("Mutation survived: the gate did not detect the defect")
print(f"Mutation detected: {len(failed)} regression case(s) fail under the <= to < defect")
