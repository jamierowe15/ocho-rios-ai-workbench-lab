"""Intelligent onboarding workflow: a state machine with auto-routing rules and an audit trail."""
from __future__ import annotations

import itertools
from datetime import datetime, timezone

STEPS = ["submitted", "manager_approval", "it_access", "equipment", "policy_acknowledgement", "complete"]
_ids = itertools.count(1)


class OnboardingWorkflow:
    def __init__(self) -> None:
        self.cases: dict[int, dict] = {}

    def create(self, employee: str, department: str, role: str, start_date: str) -> dict:
        cid = next(_ids)
        case = {"id": cid, "employee": employee, "department": department, "role": role,
                "start_date": start_date, "state": "submitted", "tasks": self._tasks(department, role), "audit": []}
        self._log(case, "created", "submitted")
        self.cases[cid] = case
        return case

    @staticmethod
    def _tasks(department: str, role: str) -> list[str]:
        tasks = ["Create network account", "Assign laptop", "Enrol in mandatory training"]
        if department.lower() in {"legal", "procurement"}:
            tasks.append("Grant contract-management system access")
        if "engineer" in role.lower():
            tasks += ["Grant source-control access", "Provision developer workstation"]
        return tasks

    def advance(self, cid: int, actor: str, approved: bool = True) -> dict:
        case = self.cases[cid]
        if case["state"] == "complete":
            raise ValueError("case already complete")
        if not approved:
            self._log(case, f"rejected by {actor}", case["state"])
            case["state"] = "rejected"
            return case
        if case["state"] == "rejected":
            raise ValueError("case was rejected")
        nxt = STEPS[STEPS.index(case["state"]) + 1]
        self._log(case, f"advanced by {actor}", nxt)
        case["state"] = nxt
        return case

    @staticmethod
    def _log(case: dict, event: str, state: str) -> None:
        case["audit"].append({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "event": event, "state": state})


WORKFLOW = OnboardingWorkflow()
