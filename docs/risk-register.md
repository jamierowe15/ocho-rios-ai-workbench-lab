# Technical risk register

| ID | Risk | Likelihood | Impact | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|
| R-01 | Model gives a wrong approval route | Medium | High | Routing rules are deterministic tools; model only summarises (ADR-0003) | engineering | Mitigated |
| R-02 | Prompt injection bypasses keyword screen | Medium | Medium | Keyword screen + controls in code; plan: classifier-based screen | engineering | Open |
| R-03 | Personal data sent to the model | Medium | High | Redaction before every model call; output check | engineering | Mitigated |
| R-04 | Provider outage | Medium | Medium | Fallbacks; drill INC-0001; US-07 open for Legal | engineering | Partly mitigated |
| R-05 | Cost growth with usage | Medium | Medium | Metering in `/api/metrics`; budget alert planned | platform | Monitoring |
| R-06 | Vulnerable dependencies | Low | High | Bandit in CI; npm audit in CI; pinned major versions | engineering | Mitigated |

## Escalation
High-impact risks without mitigation, or any change touching approval controls, are escalated to the
practice lead before work starts.

## Lessons learned
- Drills find gaps that unit tests miss (Legal review had no fallback).
- Writing evals before changing a prompt makes prompt changes safe to review.
