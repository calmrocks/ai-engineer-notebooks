"""A small async ordering agent. The model is passed in, so tests can script it."""
import asyncio
import json

from shop import ServiceTimeout

SYSTEM = {"role": "system", "content": "You take orders for a home-goods shop. Use the tools."}
MAX_HISTORY = 5


class Tools:
    def __init__(self, shop, customer):
        self.shop = shop
        self.customer = customer

    async def get_price(self, sku):
        return {"sku": sku, "cents": await self.shop.price(sku)}

    async def place_order(self, sku, call_id):
        count = await self.shop.read_stock(sku)
        if count < 1:
            return {"error": f"{sku} is out of stock"}
        await self.shop.write_stock(sku, count - 1)
        return await self._create_order(sku)

    async def _create_order(self, sku, attempts=3):
        for _ in range(attempts):
            try:
                return await self.shop.create_order(sku, self.customer)
            except ServiceTimeout:
                await asyncio.sleep(0)
        return {"error": "The order service isn't answering."}

    async def run(self, call):
        args = json.loads(call["arguments"])
        if call["name"] == "get_price":
            return await self.get_price(args["sku"])
        if call["name"] == "place_order":
            return await self.place_order(args["sku"], call["id"])
        return {"error": f"Unknown tool {call['name']}"}


async def run_tools(tools, calls):
    """Run all requested tools at once and return one tool message per call."""
    tasks = [asyncio.create_task(tools.run(call)) for call in calls]
    results = [await finished for finished in asyncio.as_completed(tasks)]
    return [{"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)}
            for call, result in zip(calls, results)]


def trim(history):
    """Keep the request small: only the most recent messages."""
    return history[-MAX_HISTORY:]


async def run_agent(model, tools, text, history=[], max_turns=8):
    """Returns {"status", "reply", "history"}.

    `model` is an async function: messages -> {"finish_reason", "content", "tool_calls"}.
    """
    history.append({"role": "user", "content": text})
    for _ in range(max_turns):
        answer = await model([SYSTEM] + trim(history))
        if answer["finish_reason"] != "tool_calls":
            history.append({"role": "assistant", "content": answer["content"]})
            return {"status": "done", "reply": answer["content"], "history": history}
        history.append({"role": "assistant", "content": answer["content"], "tool_calls": answer["tool_calls"]})
        history.extend(await run_tools(tools, answer["tool_calls"]))
    return {"status": "max_turns", "reply": "", "history": history}
