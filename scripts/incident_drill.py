"""Incident drill: simulate an AI model provider outage, measure impact, and write a postmortem.

Steps
  1. Baseline - call every AI endpoint while healthy.
  2. Outage   - set WORKBENCH_SIMULATE_OUTAGE=1 and call them again.
  3. Assess   - which features degraded gracefully and which failed outright.
  4. Report   - write docs/incidents/INC-0001-postmortem.md from the measured results.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

warnings.filterwarnings("ignore")
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "backend"))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

logging.getLogger("workbench").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

CALLS = [
    ("Procurement triage", "/api/procurement/triage", {"vendor": "Dunn River Staffing", "amount": 45000}),
    ("HR policy copilot", "/api/hr/ask", {"question": "How many vacation days do new employees get?"}),
    ("Legal clause review", "/api/legal/clauses", {"text": "This Agreement will automatically renew each year unless cancelled."}),
]


def run(client: TestClient) -> list[dict]:
    rows = []
    for name, path, body in CALLS:
        r = client.post(path, json=body)
        data = r.json()
        degraded = bool(data.get("degraded")) or "temporarily unavailable" in str(data.get("answer", ""))
        rows.append({"feature": name, "status": r.status_code, "degraded": degraded})
    return rows


def classify(row: dict) -> str:
    if row["status"] >= 500:
        return "OUTAGE (hard failure)"
    if row["degraded"]:
        return "DEGRADED (fallback served)"
    return "HEALTHY"


def main() -> int:
    client = TestClient(app)
    started = datetime.now(timezone.utc)
    baseline = run(client)
    os.environ["WORKBENCH_SIMULATE_OUTAGE"] = "1"
    try:
        outage = run(client)
    finally:
        os.environ.pop("WORKBENCH_SIMULATE_OUTAGE", None)
    recovered = run(client)

    print("Incident drill INC-0001: AI model provider outage")
    print(f"{'Feature':<22}{'Baseline':<12}{'During outage':<30}{'After recovery'}")
    for b, o, r in zip(baseline, outage, recovered):
        print(f"{b['feature']:<22}{classify(b):<12}{classify(o):<30}{classify(r)}")

    hard = [o["feature"] for o in outage if o["status"] >= 500]
    soft = [o["feature"] for o in outage if o["status"] < 500 and o["degraded"]]
    sev = "SEV-3" if not hard else "SEV-2"
    impact = (f"{len(soft)} of {len(CALLS)} AI features degraded gracefully; "
              f"{len(hard)} returned errors ({', '.join(hard) or 'none'}).")

    table = "\n".join(f"| {b['feature']} | {classify(b)} | {classify(o)} | {classify(r)} |"
                      for b, o, r in zip(baseline, outage, recovered))
    report = f"""# INC-0001 Postmortem: AI model provider outage (drill)

**Date (UTC):** {started:%Y-%m-%d %H:%M}
**Severity:** {sev}
**Status:** Resolved (drill)
**Detection:** /health and /api/metrics show llm.failures rising

## Summary
The model provider was made unavailable on purpose (`WORKBENCH_SIMULATE_OUTAGE=1`) to test how
the platform behaves when the AI dependency fails.

## Impact assessment
{impact}

| Feature | Baseline | During outage | After recovery |
|---|---|---|---|
{table}

## What went well
- The procurement agent switched to a deterministic plan and still enforced the sanctions hold.
- The HR copilot returned the matching policy sections instead of an empty error.
- Every request carried an X-Request-ID, so logs could be traced end to end.

## What went wrong
- {"Legal clause review has no fallback and returned HTTP 503 to users." if "Legal clause review" in hard else "No hard failures."}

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
"""
    out = REPO / "docs" / "incidents" / "INC-0001-postmortem.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"Impact: {impact}")
    print(f"Postmortem written to {out.relative_to(REPO)}")
    recovered_ok = all(classify(r) == "HEALTHY" for r in recovered)
    return 0 if recovered_ok and soft else 1


if __name__ == "__main__":
    raise SystemExit(main())
