# agent-plugin-architecture

A working, tested starting point for building **"Everything is a Plugin"** agents on
[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (dsh) and its
[Cordis](https://github.com/cordiverse/cordis) plugin system. Grounded in the
official repo, docs, and npm registry (checked 2026-12; dsh is **developer
preview — expect compatibility-breaking changes**).

## Status

`npm install && npm run build && npm test` → 3/3 tests green (Node ≥ 22).

```
src/plugins/greeter.ts     # Provider: Service subclass + `declare module` typing
src/plugins/consumer.ts    # Consumer: `inject: ['greeter']`, holds pending until provider mounts
src/plugins/logger.ts      # Observer: `ctx.on('app/greeted')`, no knowledge of emitters
src/plugins/greet-tool.ts  # Model-facing dsh tool (`defineTool`); see docs/harness-testing.md
test/cordis.test.ts        # Pending-injection, event flow, effect teardown on unload
examples/cordis.yml        # Loader-style composition (order-independent)
docs/harness-testing.md    # How to run the tool plugin against a real dsh app
```

## What dsh is

dsh treats **every core component** — agent loop, LLM providers, tools, context
compaction, UI — as swappable Cordis plugins written in TS/JS exporting `apply(ctx)`.
Ordering comes from `inject` dependencies, not file position; unloading a provider
cascades (dependents unload and re-queue); disposal of a plugin fiber unwinds its
services, events, and registrations.

Key facts (verified 2026-12):

- Official repo: https://github.com/deepseek-ai/deepseek-harness — 297k★, MIT,
  `master` branch, `@deepseek-ai/dsh@0.3.0-rc.4` on npm, `@deepseek-ai/cordis@4.2.1`.
- Run it: `npx @deepseek-ai/dsh web` → http://127.0.0.1:3080
- Docs: https://deepseek-harness.github.io/deepseek-harness/
  (`docs/cordis-tutorial/01..07` walks from first plugin to a harness tool)
- Packages are scoped `@deepseek-ai/dsh-*`, grouped by capability family
  (`core/`, `llm/`, `fs/`, `shell/`, `session/`, `boot/`, `bundle/` (dsh
  `--profile` patch layers), `sdk/`, …). See `packages/README.md` upstream.
- Installed/public ecosystem: ~11k plugins claimed by marketplaces (e.g.
  deepseek1024.com); awesome lists: `awesome-dsh-plugin/awesome-dsh-plugin`,
  `0xsline/awesome-deepseek-harness`.
- Agent modes: coding, PTC (parallel/scripted tool calls), minimal, creator.
  Interfaces: Web UI, desktop, `dsh-TUI`, TS/Python SDKs.

### Cordis in one screen

```ts
import { Service, type Context } from '@deepseek-ai/cordis'

class Counter extends Service {
  constructor(ctx: Context) { super(ctx, 'counter') }   // registers ctx.counter
  value = 0
  next() { return ++this.value }
}

const greeter = Object.assign(
  (ctx: Context) => { /* ctx.counter ready here */ },
  { inject: ['counter'] },                              // held PENDING until provider mounts
)

const root = new Context()
await root.plugin(Counter)
await root.plugin(greeter)
await root.fiber.dispose()                              // cascades teardown
```

Declaration merging (`declare module '@deepseek-ai/cordis' { interface Context { … } }`)
gives compile-time typing for `ctx.*`; the runtime works without it.

## Python transliteration

A dependency-free Python mirror now lives in `python/`. It preserves the
Cordis-style semantics used by the TypeScript example: provider services,
`inject`-gated pending consumers, event observers, fiber teardown/requeue, and
a model-facing greet tool.

```bash
PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test_*.py' -v
```

See [`python/README.md`](python/README.md) for the layout and runtime entry
point.

## Harness tool plugin (the real shape)

```ts
export const name = 'greet-tool'
export const inject = ['tools']

export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'greet',
    description: 'Greet the named person.',
    parameters: { name: { type: 'string', required: true, description: 'Who to greet' } },
    output: { schema: { type: 'string' },
              render: (_a, v) => [{ type: 'text', text: String(v) }] },
    async execute(args) { return `Hello, ${args.name}!` },
  }))
}
```

`dsh-tools` peers (`dsh-llm`, `dsh-agent`, `dsh-session`, …, all `0.3.0-rc.4`)
are installed as devDependencies here; the default test suite avoids them because
they expect a full harness composition — see `docs/harness-testing.md`.

## Design rules carried over from the research

1. **No privileged core.** The kernel is Cordis itself; everything else is a plugin.
2. **Cascade disposal.** Dependents of an unloaded service unload and re-queue —
   covered by `test/cordis.test.ts`.
3. **Layered config.** dsh composes profiles as patch layers
   (`packages/bundle/*/cordis.patch.yml`); do the same rather than hardcoding mounts.

## Status / caveats

- dsh is a developer preview; APIs and package names break between RCs. Pin the rc.
- The AI Mode page that seeded this repo described a hand-written kernel; the repo
  now uses the real `@deepseek-ai/cordis` instead. The invented scaffold was removed.
- kb notes tracked at `projects/agent-plugin-architecture/index` (master-kb; a
  dedicated kb project is still blocked by MCP/CLI constraints).

## Sources

- https://github.com/deepseek-ai/deepseek-harness (repo, packages/, docs/cordis-tutorial/)
- https://deepseek-harness.github.io/deepseek-harness/
- https://github.com/cordiverse/cordis
- https://github.com/topics/dsh-plugin
- Google AI Mode snapshot "github deepseek everythings a plugin" (2026-10-26)
- Context7: /websites/deepseek-harness_github_io_deepseek-harness
