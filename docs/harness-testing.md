# Testing against the real harness

The default suite (`npm test`) exercises the Cordis layer only — service
registration, `inject` ordering, events, and effect teardown — with no model
calls and no harness peer dependencies.

To run `src/plugins/greet-tool.ts` for real you need the `tools` service:

1. Install the peers (all published under `@deepseek-ai/*`):
   `@deepseek-ai/dsh-tools @deepseek-ai/dsh-llm @deepseek-ai/dsh-agent
    @deepseek-ai/dsh-error @deepseek-ai/dsh-scope @deepseek-ai/dsh-session
    @deepseek-ai/dsh-system-prompt @deepseek-ai/dsh-user-approval`
2. Compose an app with `@deepseek-ai/dsh-system-prompt` and
   `@deepseek-ai/dsh-tools` before `greet-tool` (tools injects systemPrompt).
3. Or mount everything inside a real dsh app: add this package to a
   `cordis.patch.yml` overlay with `--patch` (see the dsh docs,
   "Cordis tutorial, chapter 7 — Into the harness").

Version skew is the main risk: `dsh-*` packages are `0.3.0-rc.*` and dsh is in
developer preview. Pin everything to the same rc.
