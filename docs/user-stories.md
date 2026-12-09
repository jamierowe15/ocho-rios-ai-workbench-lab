# User stories

**Definition of Ready:** story has a user, a goal, acceptance criteria, an estimate, and no open blockers.
**Definition of Done:** code reviewed via pull request, tests added and passing in CI, Bandit clean,
prompt evals at or above 90%, docs updated, demoed to the product owner.

| ID | Story | Acceptance criteria | Est. | Status |
|---|---|---|---|---|
| US-01 | As a buyer, I want a purchase request triaged automatically so it reaches the right approver. | Under 10K routes to manager, under 100K to director, else VP with 3 bids. Trace shows every tool call. | 5 | Done |
| US-02 | As Compliance, I want any sanctions-list vendor held, whatever the AI says. | Watchlist vendor always returns HOLD, including when the model is down. | 3 | Done |
| US-03 | As an employee, I want answers to HR policy questions with sources. | Answer cites the policy file; out-of-scope questions say "could not find" and refer to HR. | 5 | Done |
| US-04 | As HR, I want personal data removed before it reaches the model. | SIN, email, phone and card numbers are replaced with placeholders; response lists what was removed. | 3 | Done |
| US-05 | As Legal, I want key contract clauses flagged with a risk rating. | Auto-renewal, liability cap, indemnity, termination, governing law, confidentiality, data residency detected; high risk recommends counsel. | 5 | Done |
| US-06 | As an HR coordinator, I want onboarding tracked step by step. | Six states, audit entry per transition, rejected or completed cases cannot advance. | 3 | Done |
| US-07 | As Legal, I want clause review to keep working when the AI provider is down. | With `WORKBENCH_SIMULATE_OUTAGE=1`, `/api/legal/clauses` returns 200 with a rule-based result and `degraded: true`. Incident drill shows no hard failures. | 2 | **Open (break/fix from INC-0001)** |
| US-08 | As the platform owner, I want to see AI usage cost. | `/api/metrics` shows calls, tokens, latency and estimated cost per prompt. | 2 | Done |
