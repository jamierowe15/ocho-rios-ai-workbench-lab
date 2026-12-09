# Architecture

```
 React app (/app)         Angular app (/legal)
 Procurement + HR UI      Contract clause review
          \                   /
           \   REST / JSON   /
            v               v
      FastAPI backend (backend/app/main.py)
      - request-ID + structured JSON logging middleware
      - input validation (Pydantic), guardrails (PII redaction, prompt-injection screen)
      |
      +-- Procurement agent (agents/orchestrator.py)
      |     plan (LLM) -> tools (deterministic) -> summarise (LLM) -> hard controls in code
      +-- HR policy copilot (rag.py)  retrieval over policy docs -> grounded answer + citations
      +-- Onboarding workflow (workflows.py)  state machine + audit trail
      +-- Legal clause extraction  structured JSON output with risk ratings
      |
      +-- Prompt library (prompt_library.json)  versioned, owned, changelogged, evaluated
      +-- LLM provider layer (llm.py)
            MockLLM (offline, deterministic)  |  AzureOpenAILLM (env-configured)
            usage metering: tokens, latency, estimated cost -> /api/metrics
```

## Request flow: purchase request triage
1. React form posts `/api/procurement/triage`.
2. Pydantic validates fields; guardrail rejects prompt-injection text; PII is redacted.
3. The planner prompt chooses tools; unknown tool names are dropped.
4. Tools run: vendor lookup, sanctions screen, spend policy, risk score.
5. The summariser prompt writes a routing decision from tool output only.
6. Code enforces the sanctions hold regardless of model output.
7. Response returns decision, summary, full trace, and `degraded` flag.

## Non-functional design
| Concern | Approach |
|---|---|
| Security | Input validation, guardrails, no secrets in code (env vars), Bandit scan in CI |
| Resilience | Rule-based fallbacks when the model is down; drill in `scripts/incident_drill.py` |
| Observability | X-Request-ID header, JSON logs, `/health`, `/api/metrics` |
| Cost | Token and cost estimate per prompt in `/api/metrics` |
| Quality | Unit + API tests, prompt evals with a 90% gate, frontend builds in CI |
