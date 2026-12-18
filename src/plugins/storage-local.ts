import { Context } from '../kernel/context';
import '../contracts/services';

export const name = 'storage-memory';

export function apply(ctx: Context) {
  const store = new Map<string, unknown[]>();
  ctx.provide('storage', {
    async append(stream: string, record: unknown) {
      const items = store.get(stream) ?? [];
      items.push(record);
      store.set(stream, items);
    },
    async readAll(stream: string) {
      return store.get(stream) ?? [];
    },
  });
}
