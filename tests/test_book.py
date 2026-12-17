import unittest

from lob.book import BUY, SELL, Fill, OrderBook


class BookTests(unittest.TestCase):
    def test_price_time_priority(self):
        b = OrderBook()
        b.add_limit(1, SELL, 101, 5)
        b.add_limit(2, SELL, 100, 5)
        b.add_limit(3, SELL, 100, 5)
        fills = b.add_limit(4, BUY, 101, 12)
        self.assertEqual(fills, [Fill(4, 2, 100, 5), Fill(4, 3, 100, 5), Fill(4, 1, 101, 2)])

    def test_rest_and_partial_fill(self):
        b = OrderBook()
        b.add_limit(1, BUY, 99, 10)
        self.assertEqual(b.add_limit(2, SELL, 98, 4), [Fill(2, 1, 99, 4)])
        self.assertEqual(b.snapshot(), ([(99, ((1, 6),))], []))

    def test_cancel_removes_level(self):
        b = OrderBook()
        b.add_limit(1, BUY, 99, 10)
        self.assertTrue(b.cancel(1))
        self.assertFalse(b.cancel(1))
        self.assertEqual(b.snapshot(), ([], []))

    def test_no_cross_when_prices_do_not_meet(self):
        b = OrderBook()
        b.add_limit(1, SELL, 105, 3)
        self.assertEqual(b.add_limit(2, BUY, 104, 3), [])


if __name__ == "__main__":
    unittest.main()
