"""Compatibility helpers for sanityops-agent tool definitions and validation.

``sanityops_agent`` dispatches tool calls straight to ``Tool.run(**tool_input)``
without a registry-level ``validate_input`` hook. The lenient behaviour is
therefore applied at the dispatch boundary: the registry hands back a thin
proxy that strips explicit ``None`` values from optional arguments before the
underlying tool executes.
"""

from __future__ import annotations

from typing import Any

from sanityops_agent.core.message import ToolDefinition
from sanityops_agent.tools.base import Tool, ToolResult
from sanityops_agent.tools.registry import ToolRegistry


def non_strict_tool_definition(tool: Any) -> ToolDefinition:
    """Build a ToolDefinition that opts out of strict tool schema mode."""
    return ToolDefinition(
        name=tool.name,
        description=tool.description,
        input_schema=tool.parameters,
        provider_config={"strict": False},
    )


def _strip_none_values(value: Any) -> Any:
    """Recursively drop keys whose value is None inside dict arguments.

    Preserves list elements and non-None scalars so optional nested fields
    (e.g. ``artifact.reason = None`` or ``artifact.schema = None``) emitted by
    OpenAI-compatible models never fail JSON Schema type validation.
    """
    if isinstance(value, dict):
        return {k: _strip_none_values(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [_strip_none_values(item) for item in value]
    return value


class _LenientToolProxy(Tool):
    """Tool proxy that sanitizes call arguments before delegating to ``run``."""

    def __init__(self, tool: Tool) -> None:
        super().__init__()
        self._tool = tool
        self.name = tool.name
        self.description = tool.description
        self.parameters = tool.parameters
        self.tags = tool.tags

    def __getattr__(self, item: str) -> Any:
        return getattr(self._tool, item)

    async def execute(self, **kwargs: Any) -> ToolResult:
        return await self._tool.execute(**_strip_none_values(kwargs))


class LenientToolRegistry(ToolRegistry):
    """ToolRegistry that ignores explicit None values on optional tool arguments."""

    def get(self, name: str) -> Tool | None:
        tool = super().get(name)
        if tool is None:
            return None
        return _LenientToolProxy(tool)
