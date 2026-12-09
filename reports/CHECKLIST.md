# Lab checklist

Run: 2026-12-09 18:54  |  PASS 21  FAIL 0  SKIP 0

| ID | Capability | Result | Evidence |
|---|---|---|---|
| C01 | Automated unit + API tests pass | PASS | 16 passed, 1 warning in 0.77s |
| C02 | Secure-coding scan (Bandit) has no medium/high findings | PASS | clean |
| C03 | Prompt evals meet the 90% quality gate | PASS | Score: 15/15 = 100% (threshold 90%) |
| C04 | Python REST API (FastAPI) with OpenAPI docs | PASS | 8 endpoints, /docs available |
| C05 | Prompt library: versioned, owned, changelogged | PASS | procurement.plan v1.2.0, procurement.summarize v1.1.0, legal.extract_clauses v2.0.0, hr.policy_answer v1.3.0 |
| C06 | AI agent orchestration: plan -> tools -> summary with trace | PASS | tools=['vendor_lookup', 'sanctions_screen', 'spend_policy', 'risk_score']; decision='ESCALATE - high risk, route to vice-president with third-party risk review' |
| C07 | Business control enforced in code even when the model is down | PASS | degraded=True; decision='HOLD - sanctions screening hit, escalate to Compliance' |
| C08 | Custom copilot with retrieval (RAG) and citations | PASS | cites ['vacation_policy.md'] |
| C09 | Guardrails: prompt injection blocked, personal data redacted | PASS | injection blocked=True; redacted=['SIN', 'EMAIL'] |
| C10 | Intelligent workflow with audit trail | PASS | state=complete, 6 audit entries, 6 auto-generated tasks |
| C11 | Structured AI extraction (contract clauses + risk) | PASS | 7 clauses, 3 high risk -> Send to Legal counsel |
| C12 | Azure OpenAI provider switch by configuration | PASS | with env -> azure-openai; without -> mock-local |
| C13 | Input validation rejects bad requests | PASS | HTTP 422 |
| C14 | Observability: request IDs, health, metrics, cost estimate | PASS | 15 requests, 5 model calls, est. cost $0.000424 |
| C15 | Incident drill: outage simulated, impact assessed, postmortem written | PASS | Impact: 2 of 3 AI features degraded gracefully; 1 returned errors (Legal clause review). / Postmortem written to docs\incidents\INC-0001-postmortem.md |
| C16 | React app: unit test + production build | PASS | vitest exit 0, build exit 0 |
| C17 | Angular app: production build | PASS | built to frontend-angular/dist/browser |
| C18 | CI pipeline: tests, security, evals, drill, builds | PASS | pytest, bandit, run_evals, incident_drill, npm audit, ng build |
| C19 | User stories with acceptance criteria, Definition of Ready/Done | PASS | 8 stories incl. open break/fix US-07 |
| C20 | Architecture + decision records (technical decisions and risks) | PASS | architecture.md + 3 ADRs |
| C21 | As-built, runbook, review checklist, risk register, estimates, KT, security notes | PASS | all present |
