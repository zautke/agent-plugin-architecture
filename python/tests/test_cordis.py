from __future__ import annotations

import asyncio
import unittest

from agent_plugin_architecture.kernel import Context
from agent_plugin_architecture.plugins import consumer, greet_tool, greeter, logger
from agent_plugin_architecture.tools import ToolsService


class CordisArchitectureTests(unittest.TestCase):
    def tearDown(self) -> None:
        if hasattr(self, "ctx"):
            self.ctx.dispose()

    def test_service_registers_under_its_name_and_greets(self) -> None:
        self.ctx = Context()
        self.ctx.plugin(greeter.GreeterService)
        self.assertEqual(self.ctx.greeter.greet("cordis"), "Hello, cordis!")

    def test_consumer_stays_pending_until_service_exists_then_fires_event(self) -> None:
        self.ctx = Context()
        logger.greeted_log.clear()
        self.ctx.plugin(logger.plugin)
        self.ctx.plugin(consumer.plugin)
        self.assertEqual(logger.greeted_log, [])

        self.ctx.plugin(greeter.GreeterService)
        self.assertEqual(logger.greeted_log, ["Hello, world!"])

    def test_unloading_provider_removes_service_and_requeues_consumer(self) -> None:
        self.ctx = Context()
        logger.greeted_log.clear()
        self.ctx.plugin(logger.plugin)
        consumer_fiber = self.ctx.plugin(consumer.plugin)
        provider_fiber = self.ctx.plugin(greeter.GreeterService)
        self.assertTrue(consumer_fiber.active)

        provider_fiber.dispose()
        self.assertIsNone(self.ctx.get("greeter"))
        self.assertFalse(consumer_fiber.active)

        self.ctx.plugin(greeter.GreeterService)
        self.assertTrue(consumer_fiber.active)
        self.assertEqual(logger.greeted_log, ["Hello, world!", "Hello, world!"])

    def test_greet_tool_registers_and_executes(self) -> None:
        self.ctx = Context()
        self.ctx.plugin(ToolsService)
        self.ctx.plugin(greet_tool.plugin)
        self.assertEqual(self.ctx.tools.names(), ("greet",))
        result = asyncio.run(self.ctx.tools.call("greet", {"name": "Python"}))
        self.assertEqual(result, "Hello, Python!")


if __name__ == "__main__":
    unittest.main()
