/**
 * Model-facing `greet` tool for the DeepSeek Harness tool pipeline.
 * Kept in src/ (typechecked) but not exercised by the default test suite:
 * running it requires the harness `tools` service and its peer packages.
 * See docs/harness-testing.md for how to wire it into a real dsh app.
 */
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'greet-tool'
export const inject = ['tools']

export function apply(ctx: Context): void {
  ctx.tools.register(defineTool({
    name: 'greet',
    description: 'Greet the named person.',
    parameters: {
      name: { type: 'string', required: true, description: 'Who to greet' },
    },
    output: {
      schema: { type: 'string' },
      render: (_args, value) => [{ type: 'text', text: String(value) }],
    },
    async execute(args) {
      return `Hello, ${args.name}!`
    },
  }))
}
