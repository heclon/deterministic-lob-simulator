"""Deliberately simple order book used as the oracle. It scans a flat list on every step."""
from __future__ import annotations

from .book import BUY, Fill


class ReferenceBook:
    def __init__(self) -> None:
        self._orders = []
        self._seq = 0

    def add_limit(self, order_id: int, side: str, price: int, qty: int) -> list:
        fills = []
        remaining = qty
        while remaining:
            cands = [o for o in self._orders if o["side"] != side and
                     (o["price"] <= price if side == BUY else o["price"] >= price)]
            if not cands:
                break
            best = min(cands, key=lambda o: (o["price"] if side == BUY else -o["price"], o["seq"]))
            q = min(remaining, best["qty"])
            fills.append(Fill(order_id, best["id"], best["price"], q))
            best["qty"] -= q
            remaining -= q
            if best["qty"] == 0:
                self._orders.remove(best)
        if remaining:
            self._seq += 1
            self._orders.append({"id": order_id, "side": side, "price": price, "qty": remaining, "seq": self._seq})
        return fills

    def cancel(self, order_id: int) -> bool:
        for o in self._orders:
            if o["id"] == order_id:
                self._orders.remove(o)
                return True
        return False

    def snapshot(self) -> tuple:
        def side(s: str, reverse: bool) -> list:
            mine = [o for o in self._orders if o["side"] == s]
            prices = sorted({o["price"] for o in mine}, reverse=reverse)
            return [(p, tuple((o["id"], o["qty"]) for o in sorted(mine, key=lambda o: o["seq"]) if o["price"] == p))
                    for p in prices]
        return side("B", True), side("S", False)
