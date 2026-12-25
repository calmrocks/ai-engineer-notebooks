"""Part 2: a token budget. Run: python -m unittest test_extension -v"""
import unittest

from helpers import ScriptedModel, ask, call, say
from agent import Tools, run_agent
from shop import Shop


class TokenBudget(unittest.IsolatedAsyncioTestCase):
    async def test_stops_before_acting_once_over_budget(self):
        shop = Shop({"MUG": 9})
        model = ScriptedModel(ask(call("a", "place_order", "MUG"), tokens=400),
                              ask(call("b", "place_order", "MUG"), tokens=700), say("ok"))
        result = await run_agent(model, Tools(shop, "ana"), "Mugs", history=[], max_tokens_total=1000)
        self.assertEqual(result["status"], "budget")
        self.assertEqual(len(shop.orders), 1, "the second order must not be placed")
        self.assertTrue(any(m["role"] == "tool" for m in result["history"]), "keep what was already done")

    async def test_a_finished_answer_is_still_returned(self):
        model = ScriptedModel(say("Here you go.", tokens=5000))
        result = await run_agent(model, Tools(Shop({}), "ana"), "Hi", history=[], max_tokens_total=1000)
        self.assertEqual((result["status"], result["reply"]), ("done", "Here you go."))

    async def test_no_budget_means_no_limit(self):
        model = ScriptedModel(ask(call("a", "get_price", "MUG"), tokens=10**9), say("ok"))
        result = await run_agent(model, Tools(Shop({}), "ana"), "Price?", history=[])
        self.assertEqual(result["status"], "done")


if __name__ == "__main__":
    unittest.main()
