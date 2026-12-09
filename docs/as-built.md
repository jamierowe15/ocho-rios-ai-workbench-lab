# As-built record

| Item | Value |
|---|---|
| Backend | Python 3.11+, FastAPI, Pydantic v2, Uvicorn |
| Frontends | React 19 + Vite 8 (`/app`), Angular 22 standalone, zoneless (`/legal`) |
| AI provider | MockLLM by default; Azure OpenAI when env vars are set |
| Prompts | `backend/app/prompt_library.json` (4 prompts, semantic versions, changelogs) |
| Data | Demo vendors, watchlist, 4 HR policy docs, sample contract under `backend/app/data/` |
| Ports | API and built UIs on http://127.0.0.1:8000 |
| Config | `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT`, `WORKBENCH_SIMULATE_OUTAGE`, `WORKBENCH_PRICE_IN_PER_1K`, `WORKBENCH_PRICE_OUT_PER_1K` |
| Build | `RUN_LAB.bat` (Windows) or `.github/workflows/ci.yml` |
| Baseline | Tagged `v1.0.0` after the first full green run |

## Configuration management
- Every change goes through a branch and pull request; CI must be green to merge.
- Prompt changes bump the prompt's semantic version and add a changelog line.
- Releases are tagged; this record is updated at each tag.
