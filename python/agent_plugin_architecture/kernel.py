"""Small, dependency-aware plugin kernel mirroring the TypeScript/Cordis example."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Callable, ClassVar, Iterable, Protocol


Cleanup = Callable[[], None]
PluginApply = Callable[["Context"], Cleanup | None]


@dataclass(frozen=True)
class PluginSpec:
    """A named plugin plus the services it needs before activation."""

    name: str
    apply: PluginApply
    inject: tuple[str, ...] = ()


class PluginLike(Protocol):
    name: ClassVar[str]


@dataclass
class Fiber:
    """Lifecycle handle for one mounted plugin."""

    context: "Context"
    name: str
    inject: tuple[str, ...] = ()
    state: str = "pending"
    cleanups: list[Cleanup] = field(default_factory=list)
    apply: PluginApply | None = None

    @property
    def active(self) -> bool:
        return self.state == "active"

    def dispose(self) -> None:
        self.context._dispose_fiber(self)


class Service:
    """Base class for provider plugins.

    Constructing a service inside ``Context.plugin`` publishes it under its
    class-level ``name`` and ties removal to the owning fiber.
    """

    name: ClassVar[str]

    def __init__(self, ctx: "Context") -> None:
        self.ctx = ctx
        ctx.provide(self.name, self)


class Context:
    """Runtime registry, event bus, and plugin lifecycle manager."""

    def __init__(self) -> None:
        self._services: dict[str, Any] = {}
        self._fibers: list[Fiber] = []
        self._pending: list[tuple[Fiber, PluginApply]] = []
        self._listeners: dict[str, list[tuple[Fiber, Callable[..., None]]]] = {}
        self._current_fiber: Fiber | None = None
        self._disposed = False

    def get(self, name: str) -> Any | None:
        return self._services.get(name)

    def __getattr__(self, name: str) -> Any:
        # Service access deliberately mirrors ``ctx.greeter`` / ``ctx.tools``.
        services = self.__dict__.get("_services", {})
        if name in services:
            return services[name]
        raise AttributeError(f"service {name!r} is not registered")

    def plugin(self, plugin: type[Service] | PluginSpec) -> Fiber:
        """Mount a service class or plugin spec.

        Plugin specs whose injected services are absent remain pending and are
        retried whenever a provider is successfully mounted.
        """
        if self._disposed:
            raise RuntimeError("context is already disposed")

        if isinstance(plugin, type) and issubclass(plugin, Service):
            fiber = Fiber(self, plugin.name, ())
            self._fibers.append(fiber)
            def mount_service(ctx: Context) -> None:
                plugin(ctx)

            self._activate_fiber(fiber, mount_service)
            self._activate_pending()
            return fiber

        if not isinstance(plugin, PluginSpec):
            raise TypeError("plugin must be a Service subclass or PluginSpec")

        fiber = Fiber(self, plugin.name, plugin.inject, apply=plugin.apply)
        self._fibers.append(fiber)
        if self._dependencies_ready(plugin.inject):
            self._activate_fiber(fiber, plugin.apply)
        else:
            self._pending.append((fiber, plugin.apply))
        self._activate_pending()
        return fiber

    def provide(self, name: str, service: Any) -> None:
        """Publish a service under the current provider fiber."""
        fiber = self._require_current_fiber()
        if name in self._services:
            raise RuntimeError(f"service {name!r} is already registered")
        self._services[name] = service

        def remove_service() -> None:
            self._remove_service(name, service, fiber)

        self._register_cleanup(remove_service)

    def on(self, event: str, callback: Callable[..., None]) -> Cleanup:
        """Subscribe to an event and bind the subscription to the current fiber."""
        fiber = self._require_current_fiber()
        listeners = self._listeners.setdefault(event, [])
        entry = (fiber, callback)
        listeners.append(entry)

        def unsubscribe() -> None:
            bucket = self._listeners.get(event, [])
            if entry in bucket:
                bucket.remove(entry)
            if not bucket:
                self._listeners.pop(event, None)

        self._register_cleanup(unsubscribe)
        return unsubscribe

    def emit(self, event: str, *args: Any, **kwargs: Any) -> None:
        """Emit an event to a snapshot of the current listeners."""
        for fiber, callback in tuple(self._listeners.get(event, ())):
            if fiber.active:
                callback(*args, **kwargs)

    def dispose(self) -> None:
        """Dispose all fibers, including plugins that are still pending."""
        for fiber in tuple(reversed(self._fibers)):
            fiber.dispose()
        self._disposed = True

    def _dependencies_ready(self, inject: Iterable[str]) -> bool:
        return all(name in self._services for name in inject)

    def _activate_fiber(self, fiber: Fiber, apply: PluginApply) -> None:
        if fiber.state == "disposed":
            return
        with self._owning(fiber):
            cleanup = apply(self)
        if cleanup is not None:
            fiber.cleanups.append(cleanup)
        fiber.state = "active"

    def _activate_pending(self) -> None:
        progress = True
        while progress:
            progress = False
            for fiber, apply in tuple(self._pending):
                if fiber.state != "pending":
                    self._pending.remove((fiber, apply))
                    continue
                if self._dependencies_ready(fiber.inject):
                    self._pending.remove((fiber, apply))
                    self._activate_fiber(fiber, apply)
                    progress = True

    def _dispose_fiber(self, fiber: Fiber) -> None:
        if fiber.state == "disposed":
            return
        if fiber.state == "pending":
            self._pending = [(item, apply) for item, apply in self._pending if item is not fiber]
            fiber.state = "disposed"
            if fiber in self._fibers:
                self._fibers.remove(fiber)
            return

        fiber.state = "disposing"
        for cleanup in reversed(fiber.cleanups):
            cleanup()
        fiber.cleanups.clear()
        fiber.state = "disposed"
        if fiber in self._fibers:
            self._fibers.remove(fiber)

    def _remove_service(self, name: str, service: Any, owner: Fiber) -> None:
        if self._services.get(name) is not service:
            return

        # Dependents lose their effects and return to the pending queue. This
        # is the Python equivalent of Cordis re-queuing injected plugins.
        for fiber in tuple(self._fibers):
            if fiber is owner or not fiber.active or name not in fiber.inject:
                continue
            self._suspend_fiber(fiber)

        del self._services[name]

    def _suspend_fiber(self, fiber: Fiber) -> None:
        fiber.state = "disposing"
        for cleanup in reversed(fiber.cleanups):
            cleanup()
        fiber.cleanups.clear()
        fiber.state = "pending"
        if fiber.apply is None:
            raise RuntimeError(f"cannot requeue plugin {fiber.name!r} without apply function")
        if not any(item is fiber for item, _ in self._pending):
            self._pending.append((fiber, fiber.apply))

    def _register_cleanup(self, cleanup: Cleanup) -> None:
        self._require_current_fiber().cleanups.append(cleanup)

    def _require_current_fiber(self) -> Fiber:
        if self._current_fiber is None:
            raise RuntimeError("plugin effects require an active fiber")
        return self._current_fiber

    @contextmanager
    def _owning(self, fiber: Fiber):
        previous = self._current_fiber
        self._current_fiber = fiber
        try:
            yield
        except Exception:
            # Roll back partially-applied effects before surfacing the error.
            for cleanup in reversed(fiber.cleanups):
                cleanup()
            fiber.cleanups.clear()
            fiber.state = "disposed"
            if fiber in self._fibers:
                self._fibers.remove(fiber)
            raise
        finally:
            self._current_fiber = previous
