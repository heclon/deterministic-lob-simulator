import hashlib
import unittest

from lob.book import OrderBook
from lob.flow import generate
from lob.reference import ReferenceBook


def run(book, events):
    out = []
    for ev in events:
        if ev[0] == "add":
            out.append(tuple(book.add_limit(*ev[1:])))
        else:
            out.append(book.cancel(ev[1]))
    return out


class EquivalenceTests(unittest.TestCase):
    def test_fast_book_matches_reference_on_generated_flow(self):
        for seed in range(40):
            events = generate(seed, 1500)
            fast, ref = OrderBook(), ReferenceBook()
            for i, ev in enumerate(events):
                a = fast.add_limit(*ev[1:]) if ev[0] == "add" else fast.cancel(ev[1])
                b = ref.add_limit(*ev[1:]) if ev[0] == "add" else ref.cancel(ev[1])
                self.assertEqual(a, b, (seed, i))
                if i % 100 == 0:
                    self.assertEqual(fast.snapshot(), ref.snapshot(), (seed, i))
            self.assertEqual(fast.snapshot(), ref.snapshot())

    def test_same_seed_gives_identical_output(self):
        def digest(seed):
            return hashlib.sha256(repr(run(OrderBook(), generate(seed, 3000))).encode()).hexdigest()
        self.assertEqual(digest(7), digest(7))
        self.assertNotEqual(digest(7), digest(8))


if __name__ == "__main__":
    unittest.main()
