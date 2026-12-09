# Secure coding notes

| Common weakness | Control in this code |
|---|---|
| Injection (incl. prompt injection) | Pydantic validation; prompt-injection screen; model never executes tools it invented |
| Sensitive data exposure | PII redaction before model calls; output check; secrets only from env vars |
| Broken access to controls | Sanctions hold enforced in code, not by prompt |
| Insecure transport | Azure endpoint must be https |
| Vulnerable components | Bandit (Python) and npm audit in CI |
| Excessive input | Field length and value limits on every request model |
