# Python transliteration

This directory mirrors the TypeScript Cordis-style example without requiring
DeepSeek Harness at runtime.

## Layout

- `agent_plugin_architecture/kernel.py` — context, service providers, fibers,
  dependency injection, event subscriptions, pending activation, and teardown.
- `agent_plugin_architecture/loader.py` — order-independent composition helper.
- `agent_plugin_architecture/tools.py` — model-facing tool registry and
  `ToolsService`.
- `agent_plugin_architecture/plugins/` — greeter provider, pending consumer,
  event logger, and greet tool.
- `tests/test_cordis.py` — lifecycle, dependency, event, teardown, and tool
  execution coverage.

## Run

From the repository root:

```bash
PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test_*.py' -v
PYTHONPATH=python python3 -m agent_plugin_architecture.main
```

The implementation is intentionally dependency-free and uses the Python
standard library. It preserves the important architecture semantics from the
TypeScript version: plugins declare injected services, unresolved consumers
remain pending, provider teardown removes services and requeues dependents,
and event/tool registrations are owned by plugin fibers.
