# Operations runbook

## Health checks
- `GET /health` returns `status`, active `provider` and prompt count.
- `GET /api/metrics` returns HTTP counts, errors, LLM calls, failures, latency and estimated cost.

## Incident: AI provider unavailable
1. **Detect:** `llm.failures` rising in `/api/metrics`; users report "temporarily unavailable".
2. **Assess impact:** run `python scripts/incident_drill.py` against a test instance to confirm which features degrade.
3. **Communicate:** notify Procurement, HR and Legal leads: affected features, workaround, next update time.
4. **Mitigate:** confirm fallbacks are serving; for Legal review, route urgent contracts to counsel manually.
5. **Resolve:** when the provider recovers, confirm `/health` and re-run the evals.
6. **Postmortem:** use `docs/incidents/INC-0001-postmortem.md` as the template; track action items as stories.

## Incident: wrong AI answer reported
1. Get the `X-Request-ID` from the user and find the log line.
2. Reproduce with the same input; add it as a new case in `backend/evals/cases.json`.
3. Fix the prompt (bump version) or the tool; evals must pass before release.
