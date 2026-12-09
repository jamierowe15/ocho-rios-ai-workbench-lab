# ADR-0003: Keep business rules and controls outside the model

**Status:** Accepted

## Context
A model can be wrong or manipulated (prompt injection). Approval thresholds and sanctions holds are controls.

## Decision
The model only plans and summarises. Thresholds, sanctions screening and risk scoring are deterministic
tools, and a sanctions hit is enforced in code after the model responds.

## Consequences
- Controls are testable and auditable.
- The agent still works (degraded) when the model is unavailable.
- Technical risk recorded: the injection screen is a keyword list and can be bypassed; see risk register R-02.
