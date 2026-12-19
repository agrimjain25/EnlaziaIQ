"""Starts a real server and calls it over HTTP. The model is not called."""
import json, os, socket, subprocess, sys, time, urllib.request, urllib.error, pathlib
import pytest
from backend import engine

ROOT = pathlib.Path(__file__).parent.parent


@pytest.fixture(scope="module")
def url(tmp_path_factory):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "GEMINI_API_KEY": "", "ADMIN_TOKEN": "test-token", "DB_PATH": str(tmp_path_factory.mktemp("d") / "r.db")}
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app:app", "--port", str(port)], cwd=ROOT, env=env)
    base = f"http://127.0.0.1:{port}"
    for _ in range(50):
        try:
            urllib.request.urlopen(base + "/api/health")
            break
        except urllib.error.URLError:
            time.sleep(0.1)
    yield base
    proc.terminate()


def call(url, path, payload=None, headers=None, raw=None):
    data = raw if raw is not None else json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url + path, data=data, headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req) as r:
            body = r.read()
            return r.status, json.loads(body) if "json" in r.headers["content-type"] else body
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_regression_suite():
    assert all(r["pass"] for r in engine.run_suite())


def test_wrong_types_stay_unknown():
    assert engine.clean_facts({"income_tax": 0, "age": True, "bank": "yes", "x": 1}) == {}


def test_verifier_blocks():
    scheme = engine.BY_ID["vayvandana"]
    ev = engine.evaluate(scheme, {})
    assert engine.verify_claim("You are eligible.", ev, scheme)["verdict"] == "blocked"
    assert engine.verify_claim("More information is needed.", ev, scheme)["verdict"] == "supported"
    done = engine.evaluate(scheme, {"age": 75})
    assert engine.verify_claim("You are eligible for 999999 rupees.", done, scheme)["verdict"] == "blocked"


def test_endpoints(url):
    assert call(url, "/api/health")[1] == {"ok": True, "ai": False, "model": None}
    status, out = call(url, "/api/evaluate", {"facts": {"age": 72}})
    assert status == 200 and {r["scheme"]: r["outcome"] for r in out["results"]}["vayvandana"] == "eligible"
    assert call(url, "/api/parse", {"text": "I am 30"})[1]["source"] == "offline-patterns; user confirmation required"
    assert call(url, "/api/explain", {"facts": {"age": 72}, "scheme": "vayvandana"})[1]["source"] == "template"
    assert call(url, "/api/decode", {"remark": "office seal missing"})[1]["matches"]
    assert call(url, "/api/evaluate", raw=b"not json")[0] == 422
    assert call(url, "/api/explain", {"scheme": "nope"})[0] == 404
    assert call(url, "/")[0] == 200 and call(url, "/js/app.js")[0] == 200
    for private in ("/backend/app.py", "/js/../../backend/app.py", "/reports.db"):
        assert call(url, private)[0] == 404


def test_report_review_flow(url):
    status, rep = call(url, "/api/reports", {"scheme": "apy", "facts": {"age": 40}, "note": "looks wrong"})
    assert status == 201 and rep["status"] == "unverified"
    assert call(url, "/api/reports")[0] == 401
    path = f"/api/reports/{rep['id']}/confirm"
    status, out = call(url, path, {"expect": "unknown"}, {"x-admin-token": "test-token"})
    assert status == 200 and out["currently_passes"] and out["case"]["facts"] == {"age": 40}
    assert out["included_in_regression_suite"]
    status, suite = call(url, "/api/regression")
    assert status == 200 and any(c["id"] == out["case"]["id"] for c in suite["results"])


def test_pathway_documents_and_mutation_gate(url):
    status, path = call(url, "/api/pathway", {"scheme": "apy", "facts": {"age": 30, "bank": False, "income_tax": False, "indian_citizen": True}})
    assert status == 200 and path["hypothetical"]["complete"] and path["hypothetical"]["changed_facts"] == ["bank"]
    status, audit = call(url, "/api/documents/audit", {"scheme": "csss", "facts": {"income": 100000}, "document_facts": {"income": 200000}, "confirmed": ["income"]})
    assert status == 200 and audit["readiness"] == "needs_attention"
    status, mutation = call(url, "/api/regression?mutate=lte")
    assert status == 200 and not mutation["passed"] and any(not x["pass"] for x in mutation["results"])


def test_consent_gated_evidence_ledger(url):
    payload = {"scheme": "apy", "facts": {"age": 30, "bank": True, "income_tax": False, "indian_citizen": True}, "document_facts": {}, "consent": False}
    assert call(url, "/api/evidence", payload)[0] == 400
    payload["consent"] = True
    status, rec = call(url, "/api/evidence", payload)
    assert status == 200 and rec["outcome"] == "eligible" and rec["facts"][0]["source"] == "user-provided"
    status, saved = call(url, f"/api/evidence/{rec['id']}")
    assert status == 200 and saved["trace"] and saved["rule_version"]


def test_upload_requires_consent(url):
    body = b'--b\r\nContent-Disposition: form-data; name="consent"\r\n\r\nno\r\n--b--\r\n'
    assert call(url, "/api/documents/extract", raw=body, headers={"Content-Type": "multipart/form-data; boundary=b"})[0] == 400


def test_browser_and_server_engines_agree():
    from backend.engine import SCHEMES
    from backend import engine as backend_engine
    profiles = [c["facts"] for c in engine.CASES] + [engine.clean_facts({})]
    profiles += [__import__("backend.engine", fromlist=["FACTS"]).clean_facts({})]
    profiles += [__import__("backend.engine", fromlist=["FACTS"]).clean_facts({"age": 18, "bank": False})]
    profiles += [__import__("backend.engine", fromlist=["FACTS"]).clean_facts({"state": "Maharashtra", "age": 31, "new_enterprise": True, "manufacturing": True, "project_cost": 4000000, "education8": True})]
    script = ("const D=require('./frontend/js/data.js'),E=require('./frontend/js/engine.js');"
              "console.log(JSON.stringify(JSON.parse(process.argv[1]).map(f=>D.SCHEMES.map(s=>E.evaluate(s,f).outcome))))")
    js = json.loads(subprocess.check_output(["node", "-e", script, json.dumps(profiles)], cwd=ROOT))
    assert js == [[engine.evaluate(s, f)["outcome"] for s in engine.SCHEMES] for f in profiles]
