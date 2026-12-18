# agent-plugin-architecture

Notes and a TypeScript boilerplate for building an **"Everything is a Plugin"** agent-harness architecture, distilled from a Google AI Mode research session (2026-10-26) on DeepSeek Harness (dsh) and its Cordis plugin system.

> "Everything is a Plugin" is the tagline and core design philosophy of **DeepSeek Harness (dsh)**, an open-source AI agent framework developed by DeepSeek AI.

## What dsh is

DeepSeek Harness (`dsh`) is an open-source, agentic, plugin-based software-development harness built on the **Cordis** plugin system. The architecture treats *every core component* — the agent loop, LLM providers, tools, context compaction, and the UI — as modular, swappable plugins written in TypeScript/JavaScript that export an `apply(ctx)` function to register services and declare dependencies.

### Key architecture & features (from the source page)

- **Cordis Plugin System.** Plugins are TS/JS modules exporting `apply(ctx)`; they register services and declare dependencies (`inject`).
- **Swappable Core Components.** Default behaviors (e.g. standard LLM summarization) can be replaced — deterministic context compaction, persistent cross-session memory — without forking.
- **Multiple Interfaces & SDKs.** Browser Web UI, Electron desktop app, terminal UI (`dsh-TUI`), plus TypeScript and Python SDKs.
- **Agent Modes.** Standard coding mode, PTC mode (parallelized/scripted tool calls), minimal mode (reduced context), creator mode (self-updating capabilities).

### Quick start (dsh itself)

```bash
npx @deepseek-ai/dsh web        # serves the Web UI at http://127.0.0.1:3080
```

From source:

```bash
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
pnpm install && pnpm run build
pnpm dsh web
```

### Ecosystem & resources

- Official repo: https://github.com/deepseek-ai/deepseek-harness
- Docs: https://deepseek-harness.github.io/deepseek-harness/ (incl. `docs/cordis-tutorial/01-first-plugin.md`, `docs/architecture.md`, `docs/user/develop/basic/index.md`)
- Community plugins: https://github.com/topics/dsh-plugin
- Course repos: [ChrisVip001/learn-deepseek-harness](https://github.com/ChrisVip001/learn-deepseek-harness) (TypeScript, 10 chapters), [hardness1020/learn-deepseek-harness](https://github.com/hardness1020/learn-deepseek-harness) (Python, 14 sections / "Mini-dsh"), [flaqai/deepeseek-harness-guide](https://github.com/flaqai/deepeseek-harness-guide)
- Notable discussions: "Everything is a plugin" — the user-side cost (#326, config complexity for end users); Three plugins that turn dsh into a companion (#866)

## Source map (official repo, per the tab)

| Concern | Path |
| --- | --- |
| Cordis runtime | `vendor/` (`@deepseek-ai/cordis`) + `docs/cordis-tutorial/` |
| Plugin-as-loop | `packages/core/agent-loop/` (`ReactLoopAgent` registering on `ctx.agents`) |
| Tool runtime & pipeline | `packages/core/tools/` |
| Session events & JSONL persistence | `packages/core/session/`, `packages/session/session-persistence-jsonl/` |
| Capability seams & sandboxing | `packages/fs/`, `packages/shell/`, `packages/sandbox/` |
| Plugin skeleton | `docs/user/develop/basic/index.md` (`export function apply(ctx: Context)`, `cordis.yml`) |

## This repo: a minimal "my-plugin-runtime" scaffold

The tab concluded with a minimal, zero-dependency TypeScript scaffold recreating the dsh/Cordis pattern — an IoC kernel with spatial composability (dependency injection) and temporal composability (automatic cleanup on unload). Files (recreated verbatim from the page, with `plugins.config.json` filled in as a stub):

```
my-plugin-runtime/
├── src/
│   ├── kernel/
│   │   ├── context.ts          # IoC Context: service registry, lifecycle disposers, events
│   │   └── loader.ts           # Topological/dependency-aware loader (inject -> pending queue)
│   ├── contracts/
│   │   └── services.ts         # Pure TS interfaces + module augmentation for ctx.* typing
│   ├── plugins/
│   │   ├── storage-local.ts    # Service Provider plugin (storage-memory)
│   │   └── worker-loop.ts      # Service Consumer plugin (inject = ['storage'])
│   └── main.ts                 # Boot entrypoint
└── plugins.config.json         # Declarative composition layer (stub)
```

### Design rules (from the page)

1. **No privileged core.** Keep `kernel/` under ~150 lines. Everything else — logging, config loading, execution loops, HTTP/CLI interfaces — should be plugins.
2. **Cascade disposal.** Track which plugins depend on a given service so that `ctx.unload('storage-memory')` automatically unloads `worker-loop` and re-queues it as pending until a replacement storage plugin mounts.
3. **Layered config overlays.** Instead of hardcoding `loader.mount(...)` in `main.ts`, load an array of plugin entries from JSON/YAML where later layers can override or disable earlier entries by id.

### Open extensions mentioned on the page

- Cascade disposal (auto pause/re-queue of dependents on provider swap)
- YAML/JSON layered config loader (dsh's "bundle + patch" override system)
- Typed tool/command registry plugin (callable actions registered on `ctx`)

## Status / caveats

- Files under `src/` are transcribed from the AI Mode page as-is; they have not been compiled or run here (no `package.json`/`tsconfig.json` yet). `main.ts` mounts `WorkerLoop` before `StorageMemory` to demonstrate order-independent injection.
- `plugins.config.json` is a stub — the layered config loader it implies is not implemented.
- Notes tracked in kb at `projects/agent-plugin-architecture/index` (master-kb; dedicated kb project creation is currently unavailable — MCP constrained to master-kb, local CLI blocked by config permissions, remote CLI broken).

## Sources

- Google AI Mode page "github deepseek everythings a plugin" (2026-10-26) — this repo's content source
- https://github.com/deepseek-ai/deepseek-harness
- https://deepseek-harness.github.io/deepseek-harness/
- https://github.com/topics/dsh-plugin
- https://github.com/ChrisVip001/learn-deepseek-harness
