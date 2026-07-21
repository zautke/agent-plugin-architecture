"""Observer plugin: records app/greeted events without owning the emitter."""

from __future__ import annotations

from ..kernel import Context, PluginSpec


greeted_log: list[str] = []


def apply(ctx: Context) -> None:
    ctx.on("app/greeted", greeted_log.append)


plugin = PluginSpec(name="greeter-logger", apply=apply)
