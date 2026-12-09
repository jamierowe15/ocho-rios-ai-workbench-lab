# ADR-0002: Provider abstraction with an offline mock model

**Status:** Accepted

## Context
Tests and demos must run without API keys, cost or network. Production should use Azure OpenAI.

## Decision
One `BaseLLM` interface with `MockLLM` (deterministic) and `AzureOpenAILLM` (selected when
`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_DEPLOYMENT` are set).

## Consequences
- CI is free and deterministic.
- Evals against the mock prove the plumbing, not model quality; re-run evals against the real model before release.
- Switching provider is a configuration change, not a code change.
