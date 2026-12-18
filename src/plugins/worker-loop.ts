import { Context } from '../kernel/context';
import '../contracts/services';

export const name = 'worker-loop';
export const inject = ['storage'];

export async function apply(ctx: Context) {
  await ctx.storage.append('events', { type: 'boot', ts: Date.now() });
  console.log('Events:', await ctx.storage.readAll('events'));

  const timer = setInterval(() => console.log('tick'), 5000);
  // Automatically cleaned up if `worker-loop` or `storage` is unloaded
  ctx.onDispose(() => clearInterval(timer));
}
