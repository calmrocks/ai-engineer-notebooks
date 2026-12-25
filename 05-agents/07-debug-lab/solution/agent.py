"""The ordering agent with all six bugs fixed and the extension added."""
import asyncio
import json

from shop import ServiceTimeout

SYSTEM = {"role": "system", "content": "You take orders for a home-goods shop. Use the tools."}
MAX_HISTORY = 5


class Tools:
    def __init__(self, shop, customer):
        self.shop = shop
        self.customer = customer
        self._stock_lock = asyncio.Lock()

    async def get_price(self, sku):
        return {"sku": sku, "cents": await self.shop.price(sku)}

    async def place_order(self, sku, call_id):
        # Reading and writing the count must be one step, or two orders both see the last item.
        # This lock only covers one process; with several workers, let the database do it.
        async with self._stock_lock:
            count = await self.shop.read_stock(sku)
            if count < 1:
                return {"error": f"{sku} is out of stock"}
            await self.shop.write_stock(sku, count - 1)
        return await self._create_order(sku, key=call_id)

    async def _create_order(self, sku, key, attempts=3):
        for _ in range(attempts):
            try:
                return await self.shop.create_order(sku, self.customer, key=key)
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
    results = await asyncio.gather(*(tools.run(call) for call in calls))   # keeps the order of `calls`
    return [{"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)}
            for call, result in zip(calls, results)]


def trim(history):
    """Keep the request small, without separating a tool result from the call that asked for it."""
    start = max(0, len(history) - MAX_HISTORY)
    while start > 0 and history[start]["role"] == "tool":
        start -= 1
    return history[start:]


async def run_agent(model, tools, text, history=None, max_turns=8, max_tokens_total=None):
    """Returns {"status", "reply", "history"}.

    `model` is an async function: messages -> {"finish_reason", "content", "tool_calls"}.
    """
    history = [] if history is None else history
    history.append({"role": "user", "content": text})
    used = 0
    for _ in range(max_turns):
        answer = await model([SYSTEM] + trim(history))
        used += answer.get("tokens", 0)
        if answer["finish_reason"] == "length":
            return {"status": "truncated", "reply": "", "history": history}
        if answer["finish_reason"] != "tool_calls":
            history.append({"role": "assistant", "content": answer["content"]})
            return {"status": "done", "reply": answer["content"], "history": history}
        if max_tokens_total is not None and used >= max_tokens_total:
            return {"status": "budget", "reply": "", "history": history}    # stop before acting again
        history.append({"role": "assistant", "content": answer["content"], "tool_calls": answer["tool_calls"]})
        history.extend(await run_tools(tools, answer["tool_calls"]))
    return {"status": "max_turns", "reply": "", "history": history}
