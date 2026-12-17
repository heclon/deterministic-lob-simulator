"""Seeded order flow. The same seed always gives the same list of events."""
from __future__ import annotations

import random


def generate(seed: int, n: int, mid: int = 10_000, width: int = 25) -> list:
    rng = random.Random(seed)
    events, live, next_id = [], [], 1
    for _ in range(n):
        if live and rng.random() < 0.25:
            events.append(("cancel", live.pop(rng.randrange(len(live)))))
            continue
        side = "B" if rng.random() < 0.5 else "S"
        price = mid + rng.randint(-width, width)
        events.append(("add", next_id, side, price, rng.randint(1, 20)))
        live.append(next_id)
        next_id += 1
    return events
