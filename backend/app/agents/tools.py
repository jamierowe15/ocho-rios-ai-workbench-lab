"""Deterministic business tools the procurement agent can call."""
from __future__ import annotations

import json
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "data"
VENDORS = {v["name"].lower(): v for v in json.loads((_DATA / "vendors.json").read_text(encoding="utf-8"))}
WATCHLIST = {n.lower() for n in json.loads((_DATA / "watchlist.json").read_text(encoding="utf-8"))}


def vendor_lookup(request: dict) -> dict:
    v = VENDORS.get(request["vendor"].lower())
    if not v:
        return {"name": request["vendor"], "known": False, "risk_tier": "unrated", "contract_on_file": False}
    return {**v, "known": True}


def sanctions_screen(request: dict) -> dict:
    name = request["vendor"].lower()
    hit = any(name == w or name in w or w in name for w in WATCHLIST)
    return {"hit": hit, "list": "demo-watchlist"}


def spend_policy(request: dict) -> dict:
    amount = float(request["amount"])
    if amount < 10_000:
        return {"approver": "manager", "bids_required": 1}
    if amount < 100_000:
        return {"approver": "director", "bids_required": 2}
    return {"approver": "vice-president", "bids_required": 3}


def risk_score(request: dict, results: dict) -> dict:
    v = results.get("vendor_lookup") or vendor_lookup(request)
    score = {"low": 10, "medium": 40, "high": 70, "unrated": 60}.get(v.get("risk_tier", "unrated"), 60)
    if not v.get("contract_on_file"):
        score += 15
    if request.get("category") in {"saas", "data"}:
        score += 10
    if float(request["amount"]) >= 100_000:
        score += 10
    level = "high" if score >= 70 else "medium" if score >= 40 else "low"
    return {"score": min(score, 100), "level": level}


TOOLS = {
    "vendor_lookup": vendor_lookup,
    "sanctions_screen": sanctions_screen,
    "spend_policy": spend_policy,
    "risk_score": risk_score,
}
