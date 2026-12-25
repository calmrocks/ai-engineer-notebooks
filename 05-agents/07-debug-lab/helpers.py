"""Test helpers. LAB=solution runs the same tests against the solution."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "solution" if os.environ.get("LAB") == "solution" else HERE))


def call(call_id, name, sku):
    return {"id": call_id, "name": name, "arguments": f'{{"sku": "{sku}"}}'}


def ask(*calls, tokens=0):
    return {"finish_reason": "tool_calls", "content": "", "tool_calls": list(calls), "tokens": tokens}


def say(text, finish_reason="stop", tokens=0):
    return {"finish_reason": finish_reason, "content": text, "tool_calls": [], "tokens": tokens}


class ScriptedModel:
    """Plays back fixed answers, and rejects bad message lists the way a real API does."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.seen = []

    async def __call__(self, messages):
        asked = set()
        for m in messages:
            asked |= {c["id"] for c in m.get("tool_calls", [])}
            if m["role"] == "tool" and m["tool_call_id"] not in asked:
                raise ValueError(f"400: tool message {m['tool_call_id']!r} has no matching tool call")
        self.seen.append(list(messages))
        return self.answers.pop(0)
