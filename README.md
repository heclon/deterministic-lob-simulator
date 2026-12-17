# Deterministic LOB Simulator

A limit order book simulator whose runs can be reproduced exactly. All prices are generated. There are no live connections, accounts or keys, and nothing here is financial advice.

**Status: early scaffold.** The order book with price time priority, a deliberately simple reference book, a seeded order flow and the first tests exist.

## The hard part

Several agents with different latencies send orders to many books. The simulator has to give the same result for the same seed on every run and every machine, and a run restored from a snapshot has to end in exactly the same state as one that never stopped.

## Planned scale

50 instruments and 20 million events per run, at least 200,000 events per second on one core. Python with flat arrays on the hot path, pytest style tests, no database server.

## Milestones

| # | Milestone | Hours (estimate) |
|---|---|---|
| 1 | Order book, reference book and seeded flow | 3 |
| 2 | Multiple instruments and an event queue ordered by time and sequence | 4 |
| 3 | Latency model and queue position tracking | 5 |
| 4 | Agents: market maker, noise flow and a rule based taker | 4 |
| 5 | Snapshots and bit identical restore | 5 |
| 6 | Performance work and benchmarks | 4 |
| 7 | Metrics, spread and depth reports | 3 |
| 8 | A small report page and tests | 3 |

## Done when

- The fast book matches the reference on 1,000 generated flows, fill for fill.
- Two runs with the same seed give byte identical logs.
- A run restored from a snapshot at a random point ends in the same state as an uninterrupted run, on 1,000 trials.
- 20 million events run at 200,000 events per second or better on one core.

## Run

```
python3 -m unittest
```
