"""Model-facing greet tool, analogous to the dsh-tools TypeScript plugin."""

from __future__ import annotations

from ..kernel import Context, PluginSpec
from ..tools import define_tool


async def execute(args: dict[str, str]) -> str:
    return f"Hello, {args['name']}!"


def apply(ctx: Context) -> None:
    ctx.tools.register(
        define_tool(
            name="greet",
            description="Greet the named person.",
            parameters={
                "name": {
                    "type": "string",
                    "required": True,
                    "description": "Who to greet",
                }
            },
            output={"schema": {"type": "string"}},
            execute=execute,
        )
    )


plugin = PluginSpec(name="greet-tool", inject=("tools",), apply=apply)
