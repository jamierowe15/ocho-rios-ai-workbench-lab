# INC-0001 Postmortem: AI model provider outage (drill)

**Date (UTC):** 2026-12-09 23:54
**Severity:** SEV-2
**Status:** Resolved (drill)
**Detection:** /health and /api/metrics show llm.failures rising

## Summary
The model provider was made unavailable on purpose (`WORKBENCH_SIMULATE_OUTAGE=1`) to test how
the platform behaves when the AI dependency fails.

## Impact assessment
2 of 3 AI features degraded gracefully; 1 returned errors (Legal clause review).

| Feature | Baseline | During outage | After recovery |
|---|---|---|---|
| Procurement triage | HEALTHY | DEGRADED (fallback served) | HEALTHY |
| HR policy copilot | HEALTHY | DEGRADED (fallback served) | HEALTHY |
| Legal clause review | HEALTHY | OUTAGE (hard failure) | HEALTHY |

## What went well
- The procurement agent switched to a deterministic plan and still enforced the sanctions hold.
- The HR copilot returned the matching policy sections instead of an empty error.
- Every request carried an X-Request-ID, so logs could be traced end to end.

## What went wrong
- Legal clause review has no fallback and returned HTTP 503 to users.

## Action items
| # | Action | Owner | Type |
|---|---|---|---|
| 1 | Add a rule-based clause scanner as a fallback for Legal review | legal-tech | Fix |
| 2 | Alert when llm.failures rises above 5 per minute | platform | Detection |
| 3 | Add this drill to the release checklist | team | Process |

## Communication log
- Incident opened, stakeholders in Procurement, HR and Legal notified of degraded AI features.
- Status update sent when fallback behaviour was confirmed.
- Resolution notice sent after recovery checks passed.
