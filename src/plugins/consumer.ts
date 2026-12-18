/**
 * Consumer plugin: holds in PENDING until every injected service exists.
 * Ordering comes from dependencies, never from file position.
 */
import type { Context } from '@deepseek-ai/cordis'

declare module '@deepseek-ai/cordis' {
  interface Events {
    'app/greeted'(message: string): void
  }
}

export const name = 'greeter-consumer'
export const inject = ['greeter']

export function apply(ctx: Context): void {
  const message = ctx.greeter.greet('world')
  ctx.emit('app/greeted', message)
}
