from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Literal, Optional

from tools import TOOLS, ToolResult

Role = Literal["user", "assistant", "tool"]


@dataclass
class Message:
    role: Role
    content: str


@dataclass
class Agent:
    """A tiny, testable agent skeleton (no LLM yet).

    This is meant to prove the development loop:
    - maintain memory
    - route simple tool calls
    - return deterministic outputs

    Later you can swap `decide()` with an LLM-powered planner.
    """

    memory: List[Message] = field(default_factory=list)
    tools: Dict[str, Callable[[dict | None], ToolResult]] = field(default_factory=lambda: dict(TOOLS))

    def decide(self, user_text: str) -> dict:
        """Very simple policy.

        Commands:
        - /time -> call tool 'time'
        - /echo {...} -> call tool 'echo' with raw string
        Otherwise: respond.
        """
        t = user_text.strip()
        if t == "/time":
            return {"type": "tool", "name": "time", "payload": None}
        if t.startswith("/echo"):
            payload = {"text": t[len("/echo") :].strip()}
            return {"type": "tool", "name": "echo", "payload": payload}
        return {"type": "final", "text": f"ok: {user_text} (memory={len(self.memory)+1})"}

    def run_turn(self, user_text: str) -> str:
        self.memory.append(Message(role="user", content=user_text))

        action = self.decide(user_text)
        if action["type"] == "tool":
            name = action["name"]
            tool = self.tools.get(name)
            if not tool:
                out = f"tool_not_found: {name}"
                self.memory.append(Message(role="assistant", content=out))
                return out
            result = tool(action.get("payload"))
            self.memory.append(Message(role="tool", content=f"{name} -> {result.output}"))
            out = f"{name}: {result.output}"
            self.memory.append(Message(role="assistant", content=out))
            return out

        out = action["text"]
        self.memory.append(Message(role="assistant", content=out))
        return out
