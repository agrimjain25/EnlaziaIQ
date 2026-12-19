"""EnlaziaIQ API (Starlette + Pydantic) and static frontend."""
import hmac, json, os, pathlib, sqlite3, time
from collections import defaultdict, deque
from contextlib import closing

from pydantic import BaseModel, Field, ValidationError
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from backend import engine, i18n, llm, readiness, story_parser

try:  # optional additive routes; a fault here must never take down the core API
    from backend import extras
    EXTRA_ROUTES = list(extras.routes)
except Exception:  # pragma: no cover
    EXTRA_ROUTES = []

try:  # second additive route group (deep verifier, ingestion assistant); same isolation rule
    from backend import enhance
    EXTRA_ROUTES += list(enhance.routes)
except Exception:  # pragma: no cover
    pass

from backend import autopilot
autopilot.start()  # loads approved packs; schedules agents when AUTOPILOT_HOURS > 0
EXTRA_ROUTES += autopilot.routes
from backend import casework
EXTRA_ROUTES += casework.routes

WEB = pathlib.Path(__file__).parent.parent / "frontend"
DB = os.getenv("DB_PATH", "reports.db")
MAX_UPLOAD = 4 * 1024 * 1024
EVIDENCE_RETENTION_DAYS = max(1, min(365, int(os.getenv("EVIDENCE_RETENTION_DAYS", "30"))))
MIMES = {"image/jpeg": b"\xff\xd8\xff", "image/png": b"\x89PNG"}
hits = defaultdict(deque)


class Story(BaseModel):
    text: str = Field(min_length=3, max_length=2000)


class AgentStory(BaseModel):
    text: str = Field(min_length=3, max_length=2000)
    facts: dict = Field(default_factory=dict)
    jurisdiction: dict = Field(default_factory=dict)
    language: str = Field(default="en", pattern="^(en|hi|nl|es)$")


class Profile(BaseModel):
    facts: dict = Field(default_factory=dict)
    jurisdiction: dict = Field(default_factory=dict)
    language: str = Field(default="en", pattern="^(en|hi|nl|es)$")


class Question(Profile):
    scheme: str


class Claim(Question):
    claim: str = Field(min_length=3, max_length=600)


class Remark(BaseModel):
    remark: str = Field(min_length=3, max_length=1000)


class Report(Question):
    note: str = Field(min_length=3, max_length=300)


class Review(BaseModel):
    expect: str = Field(pattern="^(eligible|not|unknown)$")


class DocumentAudit(Question):
    document_facts: dict = Field(default_factory=dict)
    confirmed: list[str] = Field(default_factory=list)


class EvidenceRecord(Question):
    document_facts: dict = Field(default_factory=dict)
    consent: bool


async def body(request, model):
    raw = b""
    async for chunk in request.stream():
        raw += chunk
        if len(raw) > 20_000:
            raise HTTPException(413, "Request too large")
    try:
        return model.model_validate_json(raw)
    except ValidationError as e:
        raise HTTPException(422, "Invalid request: " + e.errors()[0]["msg"])


def scheme_of(sid):
    if sid not in engine.BY_ID:
        raise HTTPException(404, "Unknown scheme")
    return engine.BY_ID[sid]


def limit(request, cap=20):
    """Per-client, per-minute cap that protects the model quota. In-memory, single instance."""
    now = time.time()
    client = request.client.host if request.client else "?"
    if os.getenv("TRUST_PROXY") == "1":  # one trusted proxy: only the entry it appended (the last) is reliable
        client = request.headers.get("x-forwarded-for", client).split(",")[-1].strip()
    q = hits[client]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= cap:
        raise HTTPException(429, "Too many requests. Wait a minute.")
    q.append(now)


def db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, scheme TEXT, facts TEXT, note TEXT,"
                " status TEXT DEFAULT 'unverified', expect TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY, created TEXT, scheme TEXT, facts TEXT, document_facts TEXT, jurisdiction TEXT NOT NULL DEFAULT '{}', trace TEXT)")
    cols = {row[1] for row in con.execute("PRAGMA table_info(evidence)")}
    if "jurisdiction" not in cols:
        con.execute("ALTER TABLE evidence ADD COLUMN jurisdiction TEXT NOT NULL DEFAULT '{}'")
    con.execute("DELETE FROM evidence WHERE created < datetime('now', ?)", (f"-{EVIDENCE_RETENTION_DAYS} days",))
    return con


def admin(request):
    token = os.getenv("ADMIN_TOKEN", "")
    if not token or not hmac.compare_digest(request.headers.get("x-admin-token", "").encode(), token.encode()):
        raise HTTPException(401, "Reviewer token required")


async def health(request):
    return JSONResponse({"ok": True, "ai": llm.available(), "model": llm.MODEL if llm.available() else None})


async def catalog(request):
    language = request.query_params.get("lang", "en")
    if language not in ("en", "hi", "nl", "es"):
        language = "en"
    return JSONResponse({"facts": engine.FACTS, "schemes": engine.SCHEMES,
                         "freshness": [engine.freshness(s) for s in engine.SCHEMES],
                         "language": language,
                         "localized_questions": i18n.catalog_questions(engine.FACTS, language)})


async def freshness(request):
    return JSONResponse({"rules": [engine.freshness(s) for s in engine.SCHEMES],
                         "needs_attention": [s["id"] for s in engine.SCHEMES if engine.freshness(s)["status"] != "current"]})


async def parse(request):
    data = await body(request, Story)
    limit(request)
    try:
        raw = await run_in_threadpool(llm.extract_facts, data.text)
        facts, inferred = story_parser.enrich(data.text, engine.clean_facts(raw))
        return JSONResponse({"facts": facts, "inferred": inferred, "source": "llm"})
    except llm.LLMError as e:
        found = story_parser.parse_story_detailed(data.text)
        return JSONResponse({"facts": engine.clean_facts(found["facts"]), "inferred": found["inferred"],
                             "source": "offline-patterns; user confirmation required", "reason": str(e)})


async def agent(request):
    """Bounded tool orchestration: extract -> deterministic evaluate -> question -> verified explanation."""
    data = await body(request, AgentStory)
    limit(request)
    supplied = engine.clean_facts(data.facts)
    try:
        extracted, inferred = story_parser.enrich(data.text, engine.clean_facts(await run_in_threadpool(llm.extract_facts, data.text)))
        source = "Gemini extraction; user confirmation required"
    except llm.LLMError:
        found = story_parser.parse_story_detailed(data.text)
        extracted, inferred = engine.clean_facts(found["facts"]), found["inferred"]
        source = "Offline pattern extraction; user confirmation required"
    facts = engine.clean_facts({**extracted, **supplied})
    inferred = {k: v for k, v in inferred.items() if facts.get(k) == extracted.get(k)}
    results = engine.hide_irrelevant([engine.evaluate(s, facts, data.jurisdiction) for s in engine.SCHEMES], facts)
    applicable = [r for r in results if r["outcome"] != "not_applicable"]
    priority = {"eligible": 0, "unknown": 1, "not": 2}
    selected = min(applicable, key=lambda r: priority.get(r["outcome"], 3)) if applicable else None
    explanation = None
    if selected:
        scheme = engine.BY_ID[selected["scheme"]]
        if data.language != "en":
            explanation = i18n.outcome_sentence(selected["name"], selected["outcome"], data.language)
        else:
            try:
                candidate = await run_in_threadpool(llm.explain, selected)
                verdict = engine.verify_claim(candidate, selected, scheme)
                explanation = candidate if verdict["verdict"] == "supported" else template(selected)
            except llm.LLMError:
                explanation = template(selected)
    question = engine.next_question(facts, data.jurisdiction)
    if question and data.language != "en":
        question["question"] = i18n.catalog_questions(engine.FACTS, data.language)[question["fact"]]["question"]
    return JSONResponse({"facts": facts, "inferred": inferred, "source": source, "results": results,
                         "next_question": question,
                         "selected_scheme": selected["scheme"] if selected else None,
                         "explanation": explanation,
                         "language": data.language,
                         "decision_authority": "Deterministic rules engine; AI cannot override the result."})


async def evaluate(request):
    data = await body(request, Profile)
    facts = engine.clean_facts(data.facts)
    results = engine.hide_irrelevant([engine.evaluate(s, facts, data.jurisdiction) for s in engine.SCHEMES], facts)
    question = engine.next_question(facts, data.jurisdiction)
    if question and data.language != "en":
        question["question"] = i18n.catalog_questions(engine.FACTS, data.language)[question["fact"]]["question"]
    return JSONResponse({"results": results, "next_question": question, "language": data.language})


async def pathway(request):
    data = await body(request, Question)
    scheme = scheme_of(data.scheme)
    return JSONResponse(engine.pathway(scheme, engine.clean_facts(data.facts), data.jurisdiction))


async def document_audit(request):
    data = await body(request, DocumentAudit)
    scheme = scheme_of(data.scheme)
    profile = engine.clean_facts(data.facts)
    seen = engine.clean_facts(data.document_facts)
    if data.jurisdiction.get("country") and data.jurisdiction["country"] != scheme.get("jurisdiction", {}).get("country"):
        return JSONResponse({"scheme": scheme["id"], "readiness": "not_applicable", "checks": []})
    return JSONResponse(readiness.audit(scheme, profile, seen, data.confirmed))


async def evidence(request):
    data = await body(request, EvidenceRecord)
    if not data.consent:
        raise HTTPException(400, "Explicit consent is required before saving an evidence record")
    scheme = scheme_of(data.scheme)
    facts = engine.clean_facts(data.facts)
    docs = engine.clean_facts(data.document_facts)
    ev = engine.evaluate(scheme, facts, data.jurisdiction)
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    record_id = __import__("secrets").token_urlsafe(18)
    with closing(db()) as con, con:
        con.execute("INSERT INTO evidence(id,created,scheme,facts,document_facts,jurisdiction,trace) VALUES(?,?,?,?,?,?,?)",
                    (record_id, now, scheme["id"], json.dumps(facts), json.dumps(docs), json.dumps(data.jurisdiction), json.dumps(ev["trace"])))
    return JSONResponse({"id": record_id, "created": now, "scheme": scheme["id"], "rule_version": scheme["ver"],
                         "outcome": ev["outcome"], "trace": ev["trace"],
                         "facts": [{"key": k, "value": v, "source": "user-provided", "recorded_at": now} for k, v in facts.items()],
                         "documents": [{"key": k, "value": v, "source": "user-confirmed upload", "recorded_at": now} for k, v in docs.items()]})


async def get_evidence(request):
    rid = request.path_params["rid"]
    with closing(db()) as con:
        row = con.execute("SELECT created,scheme,facts,document_facts,jurisdiction,trace FROM evidence WHERE id=?", (rid,)).fetchone()
    if not row:
        raise HTTPException(404, "Evidence record not found")
    scheme = scheme_of(row[1])
    facts, docs, jurisdiction, trace = json.loads(row[2]), json.loads(row[3]), json.loads(row[4]), json.loads(row[5])
    return JSONResponse({"id": rid, "created": row[0], "scheme": row[1], "rule_version": scheme["ver"],
                         "outcome": engine.evaluate(scheme, facts, jurisdiction)["outcome"], "trace": trace, "facts": facts, "documents": docs})


async def delete_evidence(request):
    rid = request.path_params["rid"]
    with closing(db()) as con, con:
        deleted = con.execute("DELETE FROM evidence WHERE id=?", (rid,)).rowcount
    if not deleted:
        raise HTTPException(404, "Evidence record not found")
    return JSONResponse({"deleted": True})


def template(ev):
    word = {"eligible": "eligible", "not": "not eligible", "unknown": "undecided: more information is needed"}[ev["outcome"]]
    return f"Based on what you told us, the result for {ev['name']} is {word}. {ev['met']} of {ev['total']} conditions are met."


async def explain(request):
    data = await body(request, Question)
    limit(request)
    scheme = scheme_of(data.scheme)
    ev = engine.evaluate(scheme, engine.clean_facts(data.facts), data.jurisdiction)
    if data.language != "en":
        return JSONResponse({"text": i18n.outcome_sentence(ev["name"], ev["outcome"], data.language), "source": f"{data.language} reviewed template"})
    try:
        text = await run_in_threadpool(llm.explain, ev)
    except llm.LLMError as e:
        return JSONResponse({"text": template(ev), "source": "template", "reason": str(e)})
    check = engine.verify_claim(text, ev, scheme)
    if check["verdict"] != "supported":
        return JSONResponse({"text": template(ev), "source": "template", "reason": "Verifier blocked AI text: " + check["why"]})
    return JSONResponse({"text": text, "source": "llm, passed verifier"})


async def verify(request):
    data = await body(request, Claim)
    scheme = scheme_of(data.scheme)
    return JSONResponse(engine.verify_claim(data.claim, engine.evaluate(scheme, engine.clean_facts(data.facts), data.jurisdiction), scheme))


async def decode(request):
    return JSONResponse({"matches": engine.decode((await body(request, Remark)).remark)})


async def extract(request):
    """Image is held in memory, sent to the model, and discarded."""
    limit(request, 8)
    length = request.headers.get("content-length", "")
    if not length.isdigit() or int(length) > MAX_UPLOAD + 10_000:
        raise HTTPException(413, "Image must be under 4 MB")
    async with request.form(max_files=1, max_fields=2) as form:
        if form.get("consent") != "yes":
            raise HTTPException(400, "Consent is required before processing a document")
        upload = form.get("file")
        if not hasattr(upload, "read"):
            raise HTTPException(400, "No file")
        data, mime = await upload.read(), upload.content_type
    if mime not in MIMES or not data.startswith(MIMES[mime]) or len(data) > MAX_UPLOAD:
        raise HTTPException(415, "Upload a JPG or PNG under 4 MB")
    try:
        raw = await run_in_threadpool(llm.extract_document, data, mime)
    except llm.LLMError as e:
        raise HTTPException(503, str(e))
    fields, conf = {}, {}
    kinds = {"STRING": (str,), "NUMBER": (int, float), "BOOLEAN": (bool,)}
    for key, kind in llm.DOC_FIELDS.items():
        item = raw.get(key) if isinstance(raw.get(key), dict) else {}
        value, c = item.get("value"), item.get("confidence")
        ok = type(value) in kinds[kind]
        fields[key] = value if ok else (False if kind == "BOOLEAN" else "")
        conf[key] = max(0.0, min(1.0, float(c))) if ok and type(c) in (int, float) else 0.0
    return JSONResponse({"fields": fields, "conf": conf})


async def report(request):
    data = await body(request, Report)
    limit(request, 6)
    scheme_of(data.scheme)
    with closing(db()) as con, con:
        if con.execute("SELECT COUNT(*) FROM reports").fetchone()[0] >= 500:
            raise HTTPException(503, "Report queue is full")
        rid = con.execute("INSERT INTO reports(scheme,facts,note) VALUES(?,?,?)",
                          (data.scheme, json.dumps(engine.clean_facts(data.facts)), data.note)).lastrowid
    return JSONResponse({"id": rid, "status": "unverified"}, 201)


async def reports(request):
    admin(request)
    with closing(db()) as con:
        rows = con.execute("SELECT id,scheme,facts,note,status,expect FROM reports ORDER BY id DESC").fetchall()
    return JSONResponse([dict(zip(("id", "scheme", "facts", "note", "status", "expect"), (r[0], r[1], json.loads(r[2]), *r[3:]))) for r in rows])


async def confirm(request):
    """A reviewer confirms a case; the deployment regression endpoint/gate reads confirmed reports."""
    admin(request)
    data = await body(request, Review)
    rid = request.path_params["rid"]
    with closing(db()) as con, con:
        row = con.execute("SELECT scheme,facts FROM reports WHERE id=?", (rid,)).fetchone()
        if not row:
            raise HTTPException(404, "No such report")
        con.execute("UPDATE reports SET status='confirmed', expect=? WHERE id=?", (data.expect, rid))
    case = {"id": f"RG-R{rid:03}", "scheme": row[0], "note": f"Reviewed report {rid}", "facts": json.loads(row[1]), "expect": data.expect}
    return JSONResponse({"case": case, "currently_passes": engine.run_suite([case])[0]["pass"],
                         "included_in_regression_suite": True})


async def regression(request):
    results = engine.mutated_suite() if request.query_params.get("mutate") == "lte" else engine.run_suite()
    return JSONResponse({"passed": all(r["pass"] for r in results), "results": results})


async def index(request):
    return FileResponse(WEB / "index.html")


async def styles(request):
    return FileResponse(WEB / "styles.css")


async def on_error(request, exc):
    return JSONResponse({"error": exc.detail}, exc.status_code)


app = Starlette(exception_handlers={HTTPException: on_error}, routes=[
    Route("/api/health", health), Route("/api/catalog", catalog), Route("/api/freshness", freshness),
    Route("/api/parse", parse, methods=["POST"]), Route("/api/evaluate", evaluate, methods=["POST"]),
    Route("/api/agent", agent, methods=["POST"]),
    Route("/api/pathway", pathway, methods=["POST"]),
    Route("/api/documents/audit", document_audit, methods=["POST"]),
    Route("/api/evidence", evidence, methods=["POST"]), Route("/api/evidence/{rid:str}", get_evidence, methods=["GET"]),
    Route("/api/evidence/{rid:str}", delete_evidence, methods=["DELETE"]),
    Route("/api/explain", explain, methods=["POST"]), Route("/api/verify", verify, methods=["POST"]),
    Route("/api/decode", decode, methods=["POST"]), Route("/api/documents/extract", extract, methods=["POST"]),
    Route("/api/reports", report, methods=["POST"]), Route("/api/reports", reports, methods=["GET"]),
    Route("/api/reports/{rid:int}/confirm", confirm, methods=["POST"]), Route("/api/regression", regression),
    *EXTRA_ROUTES,
    Route("/", index), Route("/styles.css", styles),
    Mount("/js", StaticFiles(directory=WEB / "js")), Mount("/assets", StaticFiles(directory=WEB / "assets")),
])
