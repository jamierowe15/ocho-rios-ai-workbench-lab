"""Ocho Rios AI Workbench - REST API for Procurement, HR and Legal AI features."""
from __future__ import annotations

import json
import logging
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .agents.orchestrator import run_procurement_agent
from .guardrails import is_injection, output_is_clean, redact
from .llm import LLMError, get_llm
from .prompts import LIBRARY
from .rag import PolicyIndex
from .workflows import WORKFLOW

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("workbench")

app = FastAPI(title="Ocho Rios AI Workbench", version="1.0.0")
LLM = get_llm()
POLICIES = PolicyIndex(ROOT / "data" / "hr_policies")
METRICS: dict = {"requests": 0, "errors": 0, "by_path": {}}


@app.middleware("http")
async def observe(request: Request, call_next):
    rid = str(uuid.uuid4())[:8]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        METRICS["errors"] += 1
        raise
    ms = round((time.perf_counter() - start) * 1000, 2)
    METRICS["requests"] += 1
    METRICS["by_path"][request.url.path] = METRICS["by_path"].get(request.url.path, 0) + 1
    if response.status_code >= 500:
        METRICS["errors"] += 1
    log.info(json.dumps({"rid": rid, "method": request.method, "path": request.url.path,
                         "status": response.status_code, "ms": ms}))
    response.headers["X-Request-ID"] = rid
    return response


# ---------- models ----------
class PurchaseRequest(BaseModel):
    vendor: str = Field(min_length=1, max_length=120)
    amount: float = Field(gt=0, le=50_000_000)
    category: str = Field(default="services", max_length=40)
    description: str = Field(default="", max_length=2000)


class ContractText(BaseModel):
    text: str = Field(min_length=20, max_length=50_000)


class PolicyQuestion(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class OnboardingRequest(BaseModel):
    employee: str = Field(min_length=1, max_length=120)
    department: str = Field(max_length=60)
    role: str = Field(max_length=80)
    start_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")


class Advance(BaseModel):
    actor: str = Field(min_length=1, max_length=80)
    approved: bool = True


# ---------- platform ----------
@app.get("/health")
def health() -> dict:
    return {"status": "ok", "provider": LLM.name, "prompts": len(LIBRARY.ids())}


@app.get("/api/metrics")
def metrics() -> dict:
    return {"http": METRICS, "llm": LLM.usage.as_dict()}


@app.get("/api/prompts")
def prompts() -> list[dict]:
    return LIBRARY.catalog()


# ---------- procurement ----------
@app.post("/api/procurement/triage")
def triage(req: PurchaseRequest) -> dict:
    if is_injection(req.description):
        raise HTTPException(400, "Request blocked by guardrail: possible prompt injection")
    clean, _ = redact(req.description)
    return run_procurement_agent(LLM, {**req.model_dump(), "description": clean})


# ---------- legal ----------
@app.post("/api/legal/clauses")
def clauses(body: ContractText) -> dict:
    if is_injection(body.text):
        raise HTTPException(400, "Request blocked by guardrail: possible prompt injection")
    system, user = LIBRARY.render("legal.extract_clauses", contract=body.text)
    try:
        data = json.loads(LLM.complete(system, user, prompt_id="legal.extract_clauses", json_mode=True))
    except LLMError as exc:
        raise HTTPException(503, f"AI service degraded: {exc}") from exc
    found = data.get("clauses", [])
    high = sum(1 for c in found if c.get("risk") == "high")
    return {"clauses": found, "high_risk_count": high,
            "recommendation": "Send to Legal counsel" if high else "Standard review",
            "disclaimer": "Decision support only - not legal advice."}


# ---------- hr ----------
@app.post("/api/hr/ask")
def ask(body: PolicyQuestion) -> dict:
    if is_injection(body.question):
        raise HTTPException(400, "Request blocked by guardrail: possible prompt injection")
    question, pii = redact(body.question)
    context = POLICIES.search(question, k=3)
    system, user = LIBRARY.render("hr.policy_answer", payload=json.dumps({"question": question, "context": context}))
    try:
        data = json.loads(LLM.complete(system, user, prompt_id="hr.policy_answer", json_mode=True))
    except LLMError:
        data = {"answer": "The assistant is temporarily unavailable. Matching policy sections are listed below.",
                "citations": sorted({c["source"] for c in context})}
    if not output_is_clean(data["answer"]):
        data["answer"], _ = redact(data["answer"])
    return {**data, "redacted": pii, "retrieved": [{"source": c["source"], "score": c["score"]} for c in context]}


@app.post("/api/hr/onboarding")
def onboarding_create(body: OnboardingRequest) -> dict:
    return WORKFLOW.create(**body.model_dump())


@app.post("/api/hr/onboarding/{cid}/advance")
def onboarding_advance(cid: int, body: Advance) -> dict:
    if cid not in WORKFLOW.cases:
        raise HTTPException(404, "case not found")
    try:
        return WORKFLOW.advance(cid, body.actor, body.approved)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


# ---------- static frontends (served after they are built) ----------
_react = REPO / "frontend-react" / "dist"
_angular = REPO / "frontend-angular" / "dist" / "browser"
if _react.is_dir():
    app.mount("/app", StaticFiles(directory=_react, html=True), name="react")
if _angular.is_dir():
    app.mount("/legal", StaticFiles(directory=_angular, html=True), name="angular")


@app.get("/")
def root():
    return RedirectResponse("/app/" if _react.is_dir() else "/docs")
