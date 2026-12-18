export interface Plugin<C = any> {
  name: string;
  inject?: string[];
  apply(ctx: Context, config?: C): void | Promise<void>;
}

type Disposer = () => void | Promise<void>;

export class Context {
  private services = new Map<string, any>();
  private disposers = new Map<string, Disposer[]>();
  private listeners = new Map<string, Set<(...args: any[]) => void>>();

  constructor(private currentPlugin = 'root') {
    // Allow property access like `ctx.myService` directly on the proxy
    return new Proxy(this, {
      get(target, prop: string) {
        if (prop in target) return (target as any)[prop];
        return target.services.get(prop);
      },
    });
  }

  // Create a scoped context for a specific plugin so its side effects are tracked
  fork(pluginName: string): Context {
    const child = Object.create(this);
    child.currentPlugin = pluginName;
    return child;
  }

  // Register a capability/service onto `ctx.<name>`
  provide<T>(name: string, instance: T): void {
    this.services.set(name, instance);
    this.emit('service:ready', name, instance);
    // Automatically unregister the service if the providing plugin unloads
    this.onDispose(() => {
      this.services.delete(name);
      this.emit('service:removed', name);
    });
  }

  has(serviceName: string): boolean {
    return this.services.has(serviceName);
  }

  // Register cleanup logic tied to the current plugin's lifecycle
  onDispose(fn: Disposer): void {
    const list = this.disposers.get(this.currentPlugin) ?? [];
    list.push(fn);
    this.disposers.set(this.currentPlugin, list);
  }

  // Unload a plugin and undo all its registrations/side effects cleanly
  async unload(pluginName: string): Promise<void> {
    const list = this.disposers.get(pluginName) ?? [];
    for (const dispose of list.reverse()) {
      await dispose();
    }
    this.disposers.delete(pluginName);
  }

  on(event: string, handler: (...args: any[]) => void): () => void {
    const set = this.listeners.get(event) ?? new Set();
    set.add(handler);
    this.listeners.set(event, set);
    const off = () => set.delete(handler);
    this.onDispose(off);
    return off;
  }

  emit(event: string, ...args: any[]): void {
    this.listeners.get(event)?.forEach((fn) => fn(...args));
  }
}
