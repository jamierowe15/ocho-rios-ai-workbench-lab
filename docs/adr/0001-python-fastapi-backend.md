# ADR-0001: Python + FastAPI for the backend

**Status:** Accepted

## Context
The AI features need fast iteration, strong JSON validation and first-class support for AI libraries.

## Decision
Use Python with FastAPI and Pydantic.

## Consequences
- Automatic OpenAPI docs at `/docs` for partner teams.
- Request validation errors return 422 with no custom code.
- Risk: Python is slower than compiled options for heavy CPU work. Acceptable: the workload is I/O-bound (model calls).
