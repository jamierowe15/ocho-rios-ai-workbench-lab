# Scope and cost estimate

## Scope (story points)
| Area | Stories | Points |
|---|---|---|
| Procurement agent | US-01, US-02 | 8 |
| HR copilot + privacy | US-03, US-04 | 8 |
| Legal review | US-05, US-07 | 7 |
| Workflow | US-06 | 3 |
| Platform (metrics, cost) | US-08 | 2 |
| **Total** | | **28** |

At an assumed 10 points per one-week sprint for one associate engineer: about 3 sprints.

## Run cost (illustrative)
Token prices are configurable (`WORKBENCH_PRICE_IN_PER_1K`, `WORKBENCH_PRICE_OUT_PER_1K`).
Run the lab, then read `/api/metrics` -> `llm.estimated_cost_usd` for measured calls and multiply by
expected monthly volume. Example: 20,000 requests a month at about 600 input and 150 output tokens each
= 12M input + 3M output tokens.
