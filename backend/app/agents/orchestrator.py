"""Plan -> act -> summarise agent loop with a full trace and a rule-based fallback.

The model only plans and summarises. Business rules (thresholds, sanctions) live in
deterministic tools, and a sanctions hit is enforced in code even if the model says otherwise.
"""
from __future__ import annotations

import json

from ..llm import BaseLLM, LLMError
from ..prompts import LIBRARY
from .tools import TOOLS, risk_score


def _fallback_plan() -> list[dict]:
    return [{"tool": t, "reason": "fallback plan (model unavailable)"} for t in TOOLS]


def run_procurement_agent(llm: BaseLLM, request: dict) -> dict:
    trace: list[dict] = []
    degraded = False

    # 1. Plan
    payload = json.dumps({"request": request, "available_tools": list(TOOLS)})
    try:
        system, user = LIBRARY.render("procurement.plan", payload=payload)
        plan = json.loads(llm.complete(system, user, prompt_id="procurement.plan", json_mode=True))["steps"]
        plan = [s for s in plan if s.get("tool") in TOOLS]  # never run a tool the model invented
    except (LLMError, ValueError, KeyError):
        plan, degraded = _fallback_plan(), True
    trace.append({"step": "plan", "tools": [s["tool"] for s in plan], "degraded": degraded})

    # 2. Act
    results: dict = {}
    for step in plan:
        name = step["tool"]
        out = TOOLS[name](request, results) if name == "risk_score" else TOOLS[name](request)
        results[name] = out
        trace.append({"step": "tool", "tool": name, "reason": step.get("reason", ""), "output": out})
    if "risk_score" not in results:
        results["risk_score"] = risk_score(request, results)

    # 3. Summarise
    try:
        system, user = LIBRARY.render("procurement.summarize", payload=json.dumps({"request": request, "results": results}))
        summary = json.loads(llm.complete(system, user, prompt_id="procurement.summarize", json_mode=True))
    except (LLMError, ValueError, KeyError):
        degraded = True
        summary = {"decision": f"MANUAL REVIEW - route to {results.get('spend_policy', {}).get('approver', 'manager')}",
                   "summary": "Model unavailable; deterministic rules applied."}

    # 4. Hard control: sanctions hits always hold, whatever the model said.
    if results.get("sanctions_screen", {}).get("hit"):
        summary["decision"] = "HOLD - sanctions screening hit, escalate to Compliance"

    trace.append({"step": "summarize", "degraded": degraded})
    return {"decision": summary["decision"], "summary": summary["summary"], "results": results,
            "trace": trace, "degraded": degraded, "provider": llm.name}
