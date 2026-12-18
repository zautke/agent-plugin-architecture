import { Context, Plugin } from './context';

export class RuntimeLoader {
  private pending: Array<{ plugin: Plugin; config?: any }> = [];

  constructor(private rootCtx: Context) {}

  async mount(plugin: Plugin, config?: any): Promise<void> {
    const required = plugin.inject ?? [];
    const ready = required.every((dep) => this.rootCtx.has(dep));
    if (!ready) {
      this.pending.push({ plugin, config });
      return;
    }

    const scopedCtx = this.rootCtx.fork(plugin.name);
    await plugin.apply(scopedCtx, config);
    await this.flushPending();
  }

  private async flushPending(): Promise<void> {
    const remaining: typeof this.pending = [];
    for (const item of this.pending) {
      const ready = (item.plugin.inject ?? []).every((dep) => this.rootCtx.has(dep));
      if (ready) {
        await this.mount(item.plugin, item.config);
      } else {
        remaining.push(item);
      }
    }
    this.pending = remaining;
  }
}
