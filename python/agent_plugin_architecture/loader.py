"""Composition helper for order-independent plugin loading."""

from __future__ import annotations

from collections.abc import Iterable

from .kernel import Context, Fiber, PluginSpec


class PluginLoader:
    """Mount a group of plugins into a context.

    The context owns dependency resolution; the loader simply provides a
    convenient composition boundary for profiles and tests.
    """

    def __init__(self, context: Context | None = None) -> None:
        self.context = context or Context()

    def load(self, plugins: Iterable[PluginSpec]) -> list[Fiber]:
        return [self.context.plugin(plugin) for plugin in plugins]

    def dispose(self) -> None:
        self.context.dispose()
