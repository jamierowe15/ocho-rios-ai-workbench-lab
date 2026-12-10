<a id="readme-top"></a>

<!-- polish:hero:start -->
<p align="center"><img src=".github/assets/banner.svg" alt="Ocho Rios AI Workbench" width="100%"></p>
<p align="center">
  <a href="https://github.com/jamierowe15/ocho-rios-ai-workbench-lab/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/jamierowe15/ocho-rios-ai-workbench-lab/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Top language" src="https://img.shields.io/github/languages/top/jamierowe15/ocho-rios-ai-workbench-lab?style=flat-square">
  <img alt="Last commit" src="https://img.shields.io/github/last-commit/jamierowe15/ocho-rios-ai-workbench-lab?style=flat-square">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue?style=flat-square"></a>
</p>
<p align="center"><b>AI agent, policy copilot and clause review for Procurement, HR and Legal - FastAPI, React, Angular, RAG, evals, guardrails, Azure OpenAI switch</b></p>
<p align="center"><code>Python</code> · <code>FastAPI</code> · <code>pytest</code> · <code>Node.js</code> · <code>React</code> · <code>Angular</code> · <code>TypeScript</code> · <code>GitHub Actions</code></p>

**Highlights**

- Purchase-request triage agent with a full tool trace
- Policy copilot that answers only from documents, with citations and PII redaction
- Contract clause extraction with risk ratings
- 21-check lab checklist, prompt evals with a 90% quality gate, incident drill and CI
<!-- polish:hero:end -->

# Ocho Rios AI Workbench

AI-powered tools for three enterprise back-office teams, built as one full-stack platform:

| Team | Feature | Tech |
|---|---|---|
| **Procurement** | Purchase-request triage **agent**: plans, calls vendor / sanctions / spend-policy / risk tools, routes to the right approver | React, FastAPI, agent orchestration |
| **HR** | Policy **copilot** that answers only from policy documents, with citations and PII redaction | React, retrieval-augmented generation |
| **HR** | Onboarding **intelligent workflow**: state machine, auto-generated tasks, audit trail | FastAPI |
| **Legal** | Contract **clause review**: structured extraction of 7 clause types with risk ratings | Angular, LLM structured output |

Runs fully offline with a deterministic mock model, or against **Azure OpenAI** by setting three environment variables.

<!-- polish:demo:start -->
<p align="center"><img src=".github/assets/terminal.svg" alt="Lab run: every check passing" width="85%"></p>
<p align="center"><sub>Real results from <a href="reports/CHECKLIST.md"><code>reports/CHECKLIST.md</code></a></sub></p>
<!-- polish:demo:end -->

<!-- polish:toc:start -->
## 📑 Contents

- [Quick start (Windows)](#-quick-start-windows)
- [What the lab proves](#-what-the-lab-proves)
- [Use Azure OpenAI instead of the mock model](#-use-azure-openai-instead-of-the-mock-model)
- [Project layout](#-project-layout)
- [Open work](#-open-work)
- [Design principles](#-design-principles)
- [Architecture diagram](#-architecture-diagram)
- [Roadmap](#-roadmap)
- [License](#-license)
<!-- polish:toc:end -->

## 🚀 Quick start (Windows)

1. Install **Python 3.10+** (tick "Add to PATH") and **Node.js 20+**. Git and GitHub CLI are optional.
2. Double-click **`RUN_LAB.bat`**.

It creates a virtual environment, installs packages, runs every check below, writes
`reports/CHECKLIST.md`, then offers to open the apps at http://127.0.0.1:8000.

| URL | What |
|---|---|
| `/app/` | React: Procurement agent + HR copilot |
| `/legal/` | Angular: contract clause review |
| `/docs` | Interactive API docs (OpenAPI) |
| `/api/metrics` | Request counts, model calls, latency, estimated cost |

## ✨ What the lab proves

`scripts/checklist.py` runs each step and records PASS / FAIL with evidence:

| ID | Capability |
|---|---|
| C01 | Automated unit + API tests (pytest) |
| C02 | Secure-coding scan (Bandit) |
| C03 | Prompt evals with a 90% quality gate |
| C04 | Python REST API with OpenAPI docs |
| C05 | Versioned prompt library with owners and changelogs |
| C06 | AI agent orchestration with a full tool trace |
| C07 | Business controls enforced in code, even when the model is down |
| C08 | Copilot with retrieval and citations |
| C09 | Guardrails: prompt-injection blocking, PII redaction |
| C10 | Intelligent workflow with audit trail |
| C11 | Structured AI extraction with risk ratings |
| C12 | Azure OpenAI provider switch by configuration |
| C13 | Input validation |
| C14 | Observability: request IDs, health, metrics, cost estimate |
| C15 | Incident drill: simulated outage, impact assessment, postmortem |
| C16 | React unit test + production build |
| C17 | Angular production build |
| C18 | CI pipeline (tests, security, evals, drill, npm audit, builds) |
| C19 | User stories with acceptance criteria and Definitions of Ready/Done |
| C20 | Architecture document + decision records |
| C21 | As-built record, runbook, review checklist, risk register, estimates, knowledge transfer, security notes |

## ☁️ Use Azure OpenAI instead of the mock model

```bat
set AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com
set AZURE_OPENAI_API_KEY=<key>
set AZURE_OPENAI_DEPLOYMENT=<deployment-name>
RUN_LAB.bat
```

`/health` then reports `"provider": "azure-openai"`. Re-run `python backend/evals/run_evals.py` to score the real model.

## 📁 Project layout

```
backend/app/            FastAPI app, agents, RAG, guardrails, workflow, prompt library, LLM providers
backend/tests/          unit + API tests
backend/evals/          prompt evaluation cases and harness
frontend-react/         Procurement + HR UI
frontend-angular/       Legal clause review UI
scripts/                checklist runner, incident drill
docs/                   architecture, ADRs, user stories, runbook, risk register, estimates, as-built
.github/                CI workflow, issue templates
```

## 📝 Open work

**US-07:** Legal clause review has no fallback when the model provider is down (found by incident drill
INC-0001). See `docs/user-stories.md` and `docs/incidents/`.

## 🏗️ Design principles

- The model plans and explains; deterministic code makes control decisions.
- Every AI feature has a defined fallback.
- Prompts are versioned, reviewed and tested like code.
- Personal data is removed before any model call.

<!-- polish:diagram -->
## 🏗️ Architecture diagram

```mermaid
flowchart LR
  U["User"] --> R["React app /app/"]
  U --> A["Angular app /legal/"]
  R --> API["FastAPI backend"]
  A --> API
  API --> G["Guardrails: injection screen + PII redaction"]
  G --> AG["Procurement triage agent"]
  G --> CP["HR policy copilot"]
  G --> CL["Contract clause extraction"]
  API --> WF["Onboarding workflow + audit trail"]
  AG --> T[("Tools: vendor lookup, sanctions, spend policy, risk score")]
  CP --> D[("Policy documents: retrieval + citations")]
  AG --> PL["Versioned prompt library"]
  CP --> PL
  CL --> PL
  PL --> M{"Model provider"}
  M -->|default| MOCK["Deterministic mock model"]
  M -->|3 env vars| AZ["Azure OpenAI"]
  API --> OBS["Request IDs, metrics, cost estimate"]
```

<!-- polish:roadmap -->
## 🗺️ Roadmap

- [ ] Live Azure OpenAI deployment behind a feature flag
- [ ] Larger eval set with regression tracking
- [ ] Human review queue for low-confidence answers

## 📄 License

[MIT](LICENSE) © 2026 Jamie Rowe

<!-- polish:footer:start -->
---

<p align="center">Built by <a href="https://github.com/jamierowe15">Jamie Rowe</a> · <a href="https://github.com/jamierowe15?tab=repositories">More projects</a> · <a href="#readme-top">Back to top ↑</a></p>
<!-- polish:footer:end -->
