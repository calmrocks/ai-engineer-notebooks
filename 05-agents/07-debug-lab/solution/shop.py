"""The shop's backend. Every call is async, like a real service over the network."""
import asyncio


class ServiceTimeout(Exception):
    """No response in time. The work may or may not have been done."""


class Shop:
    def __init__(self, stock, delays=None):
        self.stock = dict(stock)
        self.orders = {}            # idempotency key -> order
        self.delays = delays or {}  # sku -> seconds a price lookup takes
        self.lose_next_response = False
        self._next_key = 0

    async def price(self, sku):
        await asyncio.sleep(self.delays.get(sku, 0))
        return {"MUG": 1200, "LAMP": 3200, "RUG": 4500}[sku]

    async def read_stock(self, sku):
        await asyncio.sleep(0)
        return self.stock[sku]

    async def write_stock(self, sku, count):
        await asyncio.sleep(0)
        self.stock[sku] = count

    async def create_order(self, sku, customer, key=None):
        """Create an order. Calling again with the same key returns the first order."""
        await asyncio.sleep(0)
        if key is None:
            self._next_key += 1
            key = f"auto-{self._next_key}"
        if key not in self.orders:
            self.orders[key] = {"order_id": f"O{len(self.orders) + 1}", "sku": sku, "customer": customer}
        if self.lose_next_response:
            self.lose_next_response = False
            raise ServiceTimeout("create_order: no response")
        return self.orders[key]
