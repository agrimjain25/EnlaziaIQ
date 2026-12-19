"""Additive routes adapted from an earlier EnlaziaIQ prototype; see THIRD_PARTY_NOTICES.md. Registered by backend.app inside a guard, so a fault here can never take down the core API.

POST /api/verify/deep    claim verifier, second layer: first gate + per-sentence trace, fact, source, clause, date and double-negative checks
POST /api/ingest/assist  propose rules from official guideline text; quote-verified draft only, nothing is saved
"""
import os, pathlib, time
from collections import defaultdict, deque

from pydantic import BaseModel, Field, ValidationError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Route

from backend import engine, ingest_assist, verifier_deep

WEB = pathlib.Path(__file__).resolve().parent.parent / "frontend"
_hits = defaultdict(deque)


class DeepClaim(BaseModel):
    scheme: str
    claim: str = Field(min_length=3, max_length=1200)
    facts: dict = Field(default_factory=dict)
    jurisdiction: dict = Field(default_factory=dict)


class IngestRequest(BaseModel):
    text: str = Field(min_length=20, max_length=12000)
    scheme_id: str | None = Field(default=None, max_length=40)
    name: str | None = Field(default=None, max_length=160)
    source: str | None = Field(default=None, max_length=400)
    use_model: bool = True


async def _body(request, model, limit=20_000):
    raw = b""
    async for chunk in request.stream():
        raw += chunk
        if len(raw) > limit:
            raise HTTPException(413, "Request too large")
    try:
        return model.model_validate_json(raw)
    except ValidationError as error:
        raise HTTPException(422, "Invalid request: " + error.errors()[0]["msg"])


def _limit(request, cap=20):
    now, queue = time.time(), _hits[request.client.host if request.client else "?"]
    while queue and now - queue[0] > 60:
        queue.popleft()
    if len(queue) >= cap:
        raise HTTPException(429, "Too many requests. Wait a minute.")
    queue.append(now)


async def verify_deep_route(request):
    data = await _body(request, DeepClaim)
    _limit(request, 60)
    scheme = engine.BY_ID.get(data.scheme)
    if not scheme:
        raise HTTPException(404, "Unknown scheme")
    facts = engine.clean_facts(data.facts)
    ev = engine.evaluate(scheme, facts, data.jurisdiction)
    return JSONResponse({**verifier_deep.verify_deep(data.claim, ev, scheme, facts), "engine_outcome": ev["outcome"],
                         "note": "Second-layer verifier. It can only be stricter than /api/verify."})


async def ingest_route(request):
    data = await _body(request, IngestRequest, 30_000)
    _limit(request, 10)
    return JSONResponse(await run_in_threadpool(ingest_assist.propose, data.text, data.scheme_id, data.name, data.source, data.use_model))


routes = [Route("/api/verify/deep", verify_deep_route, methods=["POST"]),
          Route("/api/ingest/assist", ingest_route, methods=["POST"])]
