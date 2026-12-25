"""Six bug reports, one test each. Run: python -m unittest test_agent -v"""
import json
import unittest

from helpers import ScriptedModel, ask, call, say
from agent import Tools, run_agent
from shop import Shop


class BugReports(unittest.IsolatedAsyncioTestCase):
    async def test_1_prices_are_swapped(self):
        shop = Shop({}, delays={"MUG": 0.02})
        model = ScriptedModel(ask(call("a", "get_price", "MUG"), call("b", "get_price", "LAMP")), say("ok"))
        result = await run_agent(model, Tools(shop, "ana"), "How much are the mug and the lamp?", history=[])
        answers = {m["tool_call_id"]: json.loads(m["content"])["sku"]
                   for m in result["history"] if m["role"] == "tool"}
        self.assertEqual(answers, {"a": "MUG", "b": "LAMP"})

    async def test_2_last_item_sold_twice(self):
        shop = Shop({"RUG": 1})
        model = ScriptedModel(ask(call("a", "place_order", "RUG"), call("b", "place_order", "RUG")), say("ok"))
        await run_agent(model, Tools(shop, "ana"), "Two rugs please", history=[])
        self.assertEqual(len(shop.orders), 1)

    async def test_3_customer_got_two_lamps(self):
        shop = Shop({"LAMP": 5})
        shop.lose_next_response = True
        model = ScriptedModel(ask(call("a", "place_order", "LAMP")), say("ok"))
        await run_agent(model, Tools(shop, "ana"), "One lamp please", history=[])
        self.assertEqual(len(shop.orders), 1)

    async def test_4_half_an_answer_marked_done(self):
        model = ScriptedModel(say("Your order will arrive on", finish_reason="length"))
        result = await run_agent(model, Tools(Shop({}), "ana"), "When does it arrive?", history=[])
        self.assertNotEqual(result["status"], "done")

    async def test_5_ben_sees_anas_message(self):
        await run_agent(ScriptedModel(say("hi")), Tools(Shop({}), "ana"), "I'm Ana, my card was declined")
        model = ScriptedModel(say("hi"))
        await run_agent(model, Tools(Shop({}), "ben"), "Hello, I'm Ben")
        self.assertNotIn("Ana", json.dumps(model.seen[0]))

    async def test_6_long_chats_crash(self):
        steps = [ask(call(f"{i}x", "get_price", "MUG"), call(f"{i}y", "get_price", "LAMP")) for i in range(4)]
        model = ScriptedModel(*steps, say("ok"))
        result = await run_agent(model, Tools(Shop({}), "ana"), "Compare prices four times", history=[])
        self.assertEqual(result["status"], "done")
        self.assertLess(len(model.seen[-1]), len(result["history"]), "history should still be trimmed")


class StillWorks(unittest.IsolatedAsyncioTestCase):
    """These pass from the start. Keep them passing."""

    async def test_simple_order(self):
        shop = Shop({"MUG": 2})
        model = ScriptedModel(ask(call("a", "place_order", "MUG")), say("Ordered."))
        result = await run_agent(model, Tools(shop, "ana"), "One mug", history=[])
        self.assertEqual((result["status"], result["reply"], shop.stock["MUG"]), ("done", "Ordered.", 1))

    async def test_two_orders_in_stock(self):
        shop = Shop({"MUG": 2, "LAMP": 2})
        model = ScriptedModel(ask(call("a", "place_order", "MUG"), call("b", "place_order", "LAMP")), say("ok"))
        await run_agent(model, Tools(shop, "ana"), "A mug and a lamp", history=[])
        self.assertEqual({o["sku"] for o in shop.orders.values()}, {"MUG", "LAMP"})


if __name__ == "__main__":
    unittest.main()
