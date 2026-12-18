import { Context } from './kernel/context';
import { RuntimeLoader } from './kernel/loader';
import * as WorkerLoop from './plugins/worker-loop';
import * as StorageMemory from './plugins/storage-local';

async function main() {
  const ctx = new Context();
  const loader = new RuntimeLoader(ctx);

  // Order doesn't matter—injections resolve automatically
  await loader.mount(WorkerLoop as any);
  await loader.mount(StorageMemory as any);
}

main();
