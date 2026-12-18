export interface StorageService {
  append(stream: string, record: unknown): Promise<void>;
  readAll(stream: string): Promise<unknown[]>;
}

// TypeScript Module Augmentation so `ctx.storage` is strongly typed everywhere
declare module '../kernel/context' {
  interface Context {
    storage: StorageService;
  }
}
