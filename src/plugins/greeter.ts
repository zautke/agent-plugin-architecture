/**
 * Greeter service: the canonical "provider plugin" from the Cordis tutorial.
 * A Service subclass is itself a plugin; registration is an effect tied to
 * the owning fiber, so unloading the provider removes the service.
 */
import { Service, type Context } from '@deepseek-ai/cordis'

declare module '@deepseek-ai/cordis' {
  interface Context {
    greeter: GreeterService
  }
}

export class GreeterService extends Service {
  static readonly name = 'greeter'

  constructor(ctx: Context) {
    super(ctx, 'greeter')
  }

  greet(who: string): string {
    return `Hello, ${who}!`
  }
}

export const name = 'greeter'

export function apply(ctx: Context): void {
  ctx.plugin(GreeterService)
}
