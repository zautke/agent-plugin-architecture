"""Provider plugin: the canonical greeter service."""

from __future__ import annotations

from ..kernel import Context, PluginSpec, Service


class GreeterService(Service):
    name = "greeter"

    def greet(self, who: str) -> str:
        return f"Hello, {who}!"


def apply(ctx: Context) -> None:
    # Mount the provider on the plugin fiber so teardown is owned by it.
    GreeterService(ctx)


plugin = PluginSpec(name="greeter", apply=apply)
