/**
 * Observer plugin: listens to events without knowing who emits them.
 * Records every `app/greeted` emission into the shared `greetedLog` array.
 */
import type { Context } from '@deepseek-ai/cordis'

export const name = 'greeter-logger'

export const greetedLog: string[] = []

export function apply(ctx: Context): void {
  ctx.on('app/greeted', (message: string) => {
    greetedLog.push(message)
  })
}
