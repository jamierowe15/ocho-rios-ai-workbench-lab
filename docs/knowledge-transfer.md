# Knowledge transfer guide

A new team member should be able to run, change and support the workbench in one day.

1. **Run it:** double-click `RUN_LAB.bat`. Read `reports/CHECKLIST.md`.
2. **Read the flow:** `docs/architecture.md`, then `backend/app/agents/orchestrator.py`.
3. **Change a prompt:** edit `prompt_library.json`, bump the version, add a changelog line, run
   `python backend/evals/run_evals.py`.
4. **Add an eval case:** append to `backend/evals/cases.json`.
5. **Practise a break/fix:** pick up US-07 (Legal fallback). Branch, fix, add a test, re-run the drill, open a PR.
6. **Support it:** follow `docs/runbook.md`.

## Glossary
- **Agent:** code that lets a model choose tools, runs them, then summarises.
- **RAG:** retrieval-augmented generation; the model answers from retrieved documents only.
- **Eval:** a fixed test case scoring model output; the build fails below 90%.
- **Guardrail:** a check before or after the model call (injection screen, PII redaction).
