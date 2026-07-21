"""Example composition for the transliterated Python architecture."""

from __future__ import annotations

from .kernel import Context
from .plugins import consumer, greet_tool, greeter, logger
from .tools import ToolsService


def build_context() -> Context:
    ctx = Context()
    ctx.plugin(logger.plugin)
    ctx.plugin(consumer.plugin)
    ctx.plugin(greeter.plugin)
    ctx.plugin(ToolsService)
    ctx.plugin(greet_tool.plugin)
    return ctx


if __name__ == "__main__":
    context = build_context()
    print(context.tools.names())
    context.dispose()
