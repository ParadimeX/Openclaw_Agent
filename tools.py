from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict


@dataclass
class ToolResult:
    ok: bool
    output: str
    meta: Dict[str, Any] | None = None


def tool_time(_: dict | None = None) -> ToolResult:
    """Return current UTC timestamp."""
    now = datetime.now(timezone.utc).isoformat()
    return ToolResult(ok=True, output=now, meta={"tz": "UTC"})


def tool_echo(payload: dict | None = None) -> ToolResult:
    """Echo input payload."""
    return ToolResult(ok=True, output=str(payload), meta={"type": str(type(payload))})


TOOLS = {
    "time": tool_time,
    "echo": tool_echo,
}
