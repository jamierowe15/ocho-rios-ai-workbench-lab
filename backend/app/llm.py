"""LLM provider layer.

Two providers share one interface:
  * MockLLM        - deterministic, offline, free. Used for tests, evals and demos.
  * AzureOpenAILLM - real Azure OpenAI chat completions, enabled by environment variables.

Every call is metered (approximate tokens and cost) so the team can see what
AI features cost before they scale.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field


class LLMError(Exception):
    """Raised when the model provider cannot serve a request."""


@dataclass
class Usage:
    calls: int = 0
    failures: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms_total: float = 0.0
    # Illustrative list prices per 1K tokens (configurable, not a quote).
    price_in_per_1k: float = float(os.environ.get("WORKBENCH_PRICE_IN_PER_1K", "0.00015"))
    price_out_per_1k: float = float(os.environ.get("WORKBENCH_PRICE_OUT_PER_1K", "0.0006"))
    by_prompt: dict = field(default_factory=dict)

    def record(self, prompt_id: str, p_tok: int, c_tok: int, ms: float) -> None:
        self.calls += 1
        self.prompt_tokens += p_tok
        self.completion_tokens += c_tok
        self.latency_ms_total += ms
        self.by_prompt[prompt_id] = self.by_prompt.get(prompt_id, 0) + 1

    @property
    def estimated_cost(self) -> float:
        return round(
            self.prompt_tokens / 1000 * self.price_in_per_1k
            + self.completion_tokens / 1000 * self.price_out_per_1k,
            6,
        )

    def as_dict(self) -> dict:
        return {
            "calls": self.calls,
            "failures": self.failures,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "avg_latency_ms": round(self.latency_ms_total / self.calls, 2) if self.calls else 0,
            "estimated_cost_usd": self.estimated_cost,
            "calls_by_prompt": dict(self.by_prompt),
        }


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class BaseLLM:
    name = "base"

    def __init__(self) -> None:
        self.usage = Usage()

    def complete(self, system: str, user: str, *, prompt_id: str = "adhoc", json_mode: bool = False) -> str:
        if os.environ.get("WORKBENCH_SIMULATE_OUTAGE") == "1":
            self.usage.failures += 1
            raise LLMError("model provider unavailable (simulated outage)")
        start = time.perf_counter()
        try:
            out = self._complete(system, user, json_mode=json_mode)
        except LLMError:
            self.usage.failures += 1
            raise
        ms = (time.perf_counter() - start) * 1000
        self.usage.record(prompt_id, approx_tokens(system + user), approx_tokens(out), ms)
        return out

    def _complete(self, system: str, user: str, *, json_mode: bool) -> str:  # pragma: no cover
        raise NotImplementedError


class AzureOpenAILLM(BaseLLM):
    """Azure OpenAI chat completions over plain HTTPS (no SDK dependency)."""

    name = "azure-openai"

    def __init__(self, endpoint: str, api_key: str, deployment: str, api_version: str = "2024-06-01") -> None:
        super().__init__()
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key
        self.deployment = deployment
        self.api_version = api_version

    def _complete(self, system: str, user: str, *, json_mode: bool) -> str:
        url = (
            f"{self.endpoint}/openai/deployments/{self.deployment}/chat/completions"
            f"?api-version={self.api_version}"
        )
        body = {
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(  # nosec B310
            url,
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "api-key": self.api_key},
            method="POST",
        )
        if not url.startswith("https://"):
            raise LLMError("Azure OpenAI endpoint must use https")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:  # nosec B310
                data = json.loads(resp.read())
        except (urllib.error.URLError, TimeoutError) as exc:
            raise LLMError(f"Azure OpenAI request failed: {exc}") from exc
        return data["choices"][0]["message"]["content"]


# ---------------------------------------------------------------------------
# Mock model: deterministic behaviour keyed by the "#task=" tag each prompt carries
# ---------------------------------------------------------------------------

_WORD = re.compile(r"[a-z0-9]+")


def _words(text: str) -> set[str]:
    stop = {"the", "a", "an", "is", "are", "of", "to", "and", "or", "for", "in", "on", "do", "i", "my", "what", "how", "can", "be", "it", "with", "at", "by", "if", "does", "much", "many"}
    return {w for w in _WORD.findall(text.lower()) if w not in stop}


class MockLLM(BaseLLM):
    name = "mock-local"

    def _complete(self, system: str, user: str, *, json_mode: bool) -> str:
        m = re.search(r"#task=(\w+)", system)
        task = m.group(1) if m else "echo"
        handler = getattr(self, f"_task_{task}", None)
        if handler is None:
            return json.dumps({"echo": user[:200]}) if json_mode else user[:200]
        return handler(user)

    # Agent planner: pick tools for the request.
    def _task_plan(self, user: str) -> str:
        payload = json.loads(user)
        tools = payload.get("available_tools", [])
        order = ["vendor_lookup", "sanctions_screen", "spend_policy", "risk_score"]
        steps = [{"tool": t, "reason": f"needed to evaluate the request ({t})"} for t in order if t in tools]
        return json.dumps({"steps": steps})

    # Agent summariser: turn tool results into a recommendation.
    def _task_summarize(self, user: str) -> str:
        payload = json.loads(user)
        r = payload["results"]
        risk = r.get("risk_score", {}).get("level", "unknown")
        approver = r.get("spend_policy", {}).get("approver", "manager")
        vendor = r.get("vendor_lookup", {}).get("name", payload["request"].get("vendor"))
        blocked = r.get("sanctions_screen", {}).get("hit", False)
        if blocked:
            decision = "HOLD - sanctions screening hit, escalate to Compliance"
        elif risk == "high":
            decision = f"ESCALATE - high risk, route to {approver} with third-party risk review"
        else:
            decision = f"APPROVE ROUTE - send to {approver}"
        return json.dumps({
            "decision": decision,
            "summary": f"Vendor {vendor}: risk {risk}; approval level {approver}.",
        })

    # Legal clause extraction.
    def _task_extract_clauses(self, user: str) -> str:
        rules = [
            ("auto_renewal", r"(automatically renew|auto-renew)[^.]*\.", "medium"),
            ("limitation_of_liability", r"(liability[^.]*(shall not exceed|limited to|cap)[^.]*)\.", "high"),
            ("indemnification", r"(indemnif[^.]*)\.", "high"),
            ("termination", r"(terminat[^.]*notice[^.]*)\.", "medium"),
            ("governing_law", r"(governed by the laws of[^.]*)\.", "low"),
            ("confidentiality", r"(confidential[^.]*)\.", "medium"),
            ("data_residency", r"(data[^.]*(stored|hosted|processed)[^.]*(outside|in) [A-Z][^.]*)\.", "high"),
        ]
        found = []
        for ctype, pattern, risk in rules:
            m = re.search(pattern, user, flags=re.IGNORECASE)
            if m:
                sentence = m.group(0).strip()
                found.append({"type": ctype, "text": sentence[:300], "risk": risk})
        return json.dumps({"clauses": found})

    # Retrieval-augmented answer: choose the best-matching context sentences and cite them.
    def _task_answer_with_context(self, user: str) -> str:
        payload = json.loads(user)
        q = _words(payload["question"])
        best = []
        for chunk in payload["context"]:
            for sent in re.split(r"(?<=[.!?])\s+", chunk["text"]):
                overlap = len(q & _words(sent))
                if overlap:
                    best.append((overlap, sent.strip(), chunk["source"]))
        best.sort(key=lambda x: -x[0])
        if not best:
            return json.dumps({"answer": "I could not find this in the policy documents. Please contact HR.", "citations": []})
        top = best[:2]
        answer = " ".join(s for _, s, _ in top)
        cites = sorted({src for _, _, src in top})
        return json.dumps({"answer": answer, "citations": cites})


def get_llm() -> BaseLLM:
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    key = os.environ.get("AZURE_OPENAI_API_KEY")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT")
    if endpoint and key and deployment:
        return AzureOpenAILLM(endpoint, key, deployment)
    return MockLLM()
