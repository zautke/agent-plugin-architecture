"""Model-facing tool registry used by the Python greet-tool plugin."""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, Awaitable, Callable, ClassVar

from .kernel import Service


ToolExecutor = Callable[[dict[str, Any]], Any | Awaitable[Any]]


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    parameters: dict[str, Any]
    output: dict[str, Any]
    execute: ToolExecutor


class ToolsService(Service):
    name: ClassVar[str] = "tools"

    def __init__(self, ctx) -> None:
        self._tools: dict[str, ToolDefinition] = {}
        super().__init__(ctx)

    def register(self, tool: ToolDefinition) -> None:
        if tool.name in self._tools:
            raise ValueError(f"tool {tool.name!r} is already registered")
        self._tools[tool.name] = tool

    def get(self, name: str) -> ToolDefinition | None:
        return self._tools.get(name)

    def names(self) -> tuple[str, ...]:
        return tuple(self._tools)

    async def call(self, name: str, args: dict[str, Any]) -> Any:
        tool = self._tools[name]
        result = tool.execute(args)
        if inspect.isawaitable(result):
            return await result
        return result


def define_tool(
    *,
    name: str,
    description: str,
    parameters: dict[str, Any],
    output: dict[str, Any],
    execute: ToolExecutor,
) -> ToolDefinition:
    return ToolDefinition(name, description, parameters, output, execute)
