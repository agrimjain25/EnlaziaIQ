"""Additional read-mostly API routes. Registered by backend.app inside a guard so a fault here can never take down the core API.

POST /api/agent/loop           tool-calling agent loop with a traced, verifier-gated result
POST /api/documents/deep-audit validity, authority, signature, stamp, name and value checks for one document
GET  /api/quality              rule-pack validation, regression coverage and the latest measured benchmark reports
"""
import json, pathlib, time
from collections import defaultdict, deque

from pydantic import BaseModel, Field, ValidationError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse
from starlette.routing import Route

from backend import agent_loop, boundary, engine, packcheck, readiness_ext

BENCH = pathlib.Path(__file__).resolve().parent.parent / "benchmarks"
_hits = defaultdict(deque)


class LoopRequest(BaseModel):
    text: str = Field(default="", max_length=2000)
    facts: dict = Field(default_factory=dict)
    jurisdiction: dict = Field(default_factory=dict)
    language: str = Field(default="en", pattern="^(en|hi|nl|es)$")
    read_only: bool = False  # "Read my story": one extraction step only, no controller, explanation or verifier calls


class DeepAudit(BaseModel):
    scheme: str
    document: str
    fields: dict = Field(default_factory=dict)
    facts: dict = Field(default_factory=dict)
    applicant_name: str | None = Field(default=None, max_length=120)
    confirmed: bool = False


async def _body(request, model):
    raw = b""
    async for chunk in request.stream():
        raw += chunk
        if len(raw) > 20_000:
            raise HTTPException(413, "Request too large")
    try:
        return model.model_validate_json(raw)
    except ValidationError as error:
        raise HTTPException(422, "Invalid request: " + error.errors()[0]["msg"])


def _limit(request, cap=12):
    now, queue = time.time(), _hits[request.client.host if request.client else "?"]
    while queue and now - queue[0] > 60:
        queue.popleft()
    if len(queue) >= cap:
        raise HTTPException(429, "Too many requests. Wait a minute.")
    queue.append(now)


async def agent_loop_route(request):
    data = await _body(request, LoopRequest)
    _limit(request)
    if data.read_only:
        result = await run_in_threadpool(agent_loop.run_agent, data.text, data.facts, data.jurisdiction, data.language,
                                         False, 1)
    else:
        result = await run_in_threadpool(agent_loop.run_agent, data.text, data.facts, data.jurisdiction, data.language)
    return JSONResponse(result)


async def deep_audit(request):
    data = await _body(request, DeepAudit)
    if data.scheme not in engine.BY_ID:
        raise HTTPException(404, "Unknown scheme")
    if not data.confirmed:
        raise HTTPException(400, "Fields must be reviewed and confirmed by the user before they are audited")
    fields = {k: v for k, v in data.fields.items() if k in ("issued", "authority", "signature", "stamp", "name", "income")}
    return JSONResponse(readiness_ext.audit_document(data.scheme, data.document, fields, engine.clean_facts(data.facts), data.applicant_name))


async def quality(request):
    cov = packcheck.coverage(engine.CASES + boundary.load())
    reports = {}
    for name in ("mutation-report", "scale-report", "verifier-report", "document-report", "ux-report", "last-report"):
        path = BENCH / f"{name}.json"
        if path.exists():
            reports[name] = json.loads(path.read_text(encoding="utf-8"))
    return JSONResponse({"pack_findings": packcheck.validate_all(),
                         "regression_coverage": {k: cov[k] for k in ("rules", "fully_covered", "percent")},
                         "regression_cases": {"core": len(engine.CASES), "extended": len(boundary.load())},
                         "reports": reports,
                         "note": "Synthetic rule-contract measurements; not real-world eligibility accuracy."})


routes = [Route("/api/agent/loop", agent_loop_route, methods=["POST"]),
          Route("/api/documents/deep-audit", deep_audit, methods=["POST"]),
          Route("/api/quality", quality)]
