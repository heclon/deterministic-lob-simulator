"""Limit order book with price-time priority. Prices and quantities are integers."""
from __future__ import annotations

from bisect import bisect_left, insort
from collections import deque
from dataclasses import dataclass

BUY, SELL = "B", "S"


@dataclass
class Order:
    id: int
    side: str
    price: int
    qty: int


@dataclass(frozen=True)
class Fill:
    taker: int
    maker: int
    price: int
    qty: int


class OrderBook:
    def __init__(self) -> None:
        self._levels = {BUY: {}, SELL: {}}  # side -> price -> deque[Order]
        self._prices = {BUY: [], SELL: []}  # side -> ascending list of prices
        self._index = {}  # resting order id -> Order

    def add_limit(self, order_id: int, side: str, price: int, qty: int) -> list:
        if order_id in self._index:
            raise ValueError("duplicate order id")
        if side not in (BUY, SELL) or price <= 0 or qty <= 0:
            raise ValueError("invalid order")
        fills = []
        remaining = qty
        other = SELL if side == BUY else BUY
        while remaining and self._prices[other]:
            best = self._prices[other][0] if side == BUY else self._prices[other][-1]
            if (side == BUY and best > price) or (side == SELL and best < price):
                break
            remaining = self._match(other, best, order_id, remaining, fills)
        if remaining:
            self._rest(Order(order_id, side, price, remaining))
        return fills

    def cancel(self, order_id: int) -> bool:
        order = self._index.pop(order_id, None)
        if order is None:
            return False
        level = self._levels[order.side][order.price]
        level.remove(order)
        if not level:
            self._drop_level(order.side, order.price)
        return True

    def snapshot(self) -> tuple:
        """Bids from best to worst and asks from best to worst, with the queue of each level."""
        def side(s: str, reverse: bool) -> list:
            prices = sorted(self._levels[s], reverse=reverse)
            return [(p, tuple((o.id, o.qty) for o in self._levels[s][p])) for p in prices]
        return side(BUY, True), side(SELL, False)

    def _match(self, other: str, price: int, taker: int, remaining: int, fills: list) -> int:
        level = self._levels[other][price]
        while remaining and level:
            maker = level[0]
            qty = min(remaining, maker.qty)
            fills.append(Fill(taker, maker.id, price, qty))
            maker.qty -= qty
            remaining -= qty
            if maker.qty == 0:
                level.popleft()
                del self._index[maker.id]
        if not level:
            self._drop_level(other, price)
        return remaining

    def _rest(self, order: Order) -> None:
        levels = self._levels[order.side]
        if order.price not in levels:
            levels[order.price] = deque()
            insort(self._prices[order.side], order.price)
        levels[order.price].append(order)
        self._index[order.id] = order

    def _drop_level(self, side: str, price: int) -> None:
        del self._levels[side][price]
        prices = self._prices[side]
        del prices[bisect_left(prices, price)]
