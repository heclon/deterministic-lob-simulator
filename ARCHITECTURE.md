# Architecture

Planned design. `lob/book.py`, `lob/reference.py` and `lob/flow.py` exist today.

```
seeded flow -> event log -> simulator core: books, matching, latency queues -> fills, snapshots
                                   ^                                   |
                  restore from snapshot, then continue                 v
                                                   reference book (slow and simple) checks every step
```

- Prices and quantities are integers, so results are exact.
- Every random draw comes from a stored seed. The same seed and log give identical output.
- A snapshot taken in the middle of a run must continue to the same final state as an uninterrupted run.
- The reference book scans a flat list on every step and is the oracle for the fast book.
