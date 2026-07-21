"""Consumer plugin: held pending until the greeter service exists."""

from __future__ import annotations

from ..kernel import Context, PluginSpec


def apply(ctx: Context) -> None:
    message = ctx.greeter.greet("world")
    ctx.emit("app/greeted", message)


plugin = PluginSpec(name="greeter-consumer", inject=("greeter",), apply=apply)
