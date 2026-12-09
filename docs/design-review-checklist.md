# Design and prototype review checklist

Used in quality reviews before a feature is built and again before release.

- [ ] Requirement traced to a user story with acceptance criteria
- [ ] Business rules live in deterministic code, not only in a prompt
- [ ] Inputs validated; size limits set
- [ ] Prompt-injection and PII handling considered
- [ ] Fallback behaviour defined for model outage
- [ ] Prompt versioned, owned and covered by eval cases
- [ ] Logging includes request ID; no personal data in logs
- [ ] Cost estimate per request recorded
- [ ] Tests and docs updated; ADR written for significant decisions
