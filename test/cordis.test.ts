import assert from 'node:assert/strict'
import { test } from 'node:test'
import { Context } from '@deepseek-ai/cordis'
import { GreeterService } from '../src/plugins/greeter.ts'
import { name as consumerName, inject, apply as consumerApply } from '../src/plugins/consumer.ts'
import { name as loggerName, apply as loggerApply, greetedLog } from '../src/plugins/logger.ts'

test('service registers under its name and greets', async () => {
  const ctx = new Context()
  await ctx.plugin(GreeterService)
  assert.equal(ctx.greeter.greet('cordis'), 'Hello, cordis!')
  await ctx.fiber.dispose()
})

test('consumer stays pending until the service exists, then fires the event', async () => {
  const ctx = new Context()
  greetedLog.length = 0
  await ctx.plugin({ name: loggerName, apply: loggerApply })
  // mount consumer BEFORE the provider: inject must hold it pending
  const fiber = await ctx.plugin({ name: consumerName, inject, apply: consumerApply })
  assert.equal(greetedLog.length, 0)
  await ctx.plugin(GreeterService)
  // let the pending fiber start
  await new Promise((r) => setImmediate(r))
  assert.deepEqual(greetedLog, ['Hello, world!'])
  await ctx.fiber.dispose()
})

test('unloading the provider removes the service (effect teardown)', async () => {
  const ctx = new Context()
  const fiber = await ctx.plugin(GreeterService)
  assert.ok(ctx.get('greeter'))
  await fiber.dispose()
  assert.equal(ctx.get('greeter'), undefined)
  await ctx.fiber.dispose()
})
