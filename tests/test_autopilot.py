import pytest
from backend import autopilot as ap, engine

TEXT = "1. The applicant must be aged 18 to 40 years. 2. The applicant must have a bank account. " * 3


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(ap, "DB", str(tmp_path / "t.db"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    schemes, by_id = list(engine.SCHEMES), dict(engine.BY_ID)
    yield
    engine.SCHEMES[:] = schemes
    engine.BY_ID.clear()
    engine.BY_ID.update(by_id)


def test_draft_needs_approval_before_it_goes_live():
    trace = []
    assert ap.propose(trace, "new", "new_demo", "Demo Yojana", "https://demo.gov.in/x", TEXT)
    assert "new_demo" not in engine.BY_ID
    pid = ap.query("SELECT id FROM ap_proposals")[0][0]
    with pytest.raises(ValueError):
        ap.approve(pid, "me")  # no model critic ran, so it is blocked
    ap.approve(pid, "me", override=True, edits={"value": "Demo benefit"})
    assert engine.evaluate(engine.BY_ID["new_demo"], {"age": 25, "bank": True})["outcome"] == "eligible"


def test_watcher_baselines_then_flags_a_change(monkeypatch):
    engine.SCHEMES[:] = engine.SCHEMES[:1]
    page = [TEXT]
    monkeypatch.setattr(ap, "fetch", lambda url: (page[0], ""))
    ap.watch([])
    assert not ap.query("SELECT * FROM ap_proposals")
    page[0] = TEXT.replace("40", "45")
    ap.watch([])
    assert ap.query("SELECT kind FROM ap_proposals") == [("update",)]


def test_scout_only_accepts_official_hosts():
    assert ap.official("https://x.gov.in/a")
    assert not ap.official("https://gov.in.evil.com/a")
    assert not ap.official("http://x.gov.in/a")


def test_placeholder_and_bad_edits_are_refused():
    ap.propose([], "new", "new_demo", "Demo Yojana", "https://demo.gov.in/x", TEXT)
    pid = ap.query("SELECT id FROM ap_proposals")[0][0]
    with pytest.raises(ValueError):
        ap.approve(pid, "me", override=True)
    with pytest.raises(ValueError):
        ap.approve(pid, "me", override=True, edits={"value": "x", "rules": [{"id": "A1", "fact": "nope", "op": "eq", "value": 1}]})
    assert "new_demo" not in engine.BY_ID


def test_watcher_skips_homepages(monkeypatch):
    engine.SCHEMES[:] = [{**engine.BY_ID["mudra"]}]
    monkeypatch.setattr(ap, "fetch", lambda url: pytest.fail("homepage must not be fetched"))
    trace = []
    ap.watch(trace)
    assert trace[0]["status"] == "needs_document"
