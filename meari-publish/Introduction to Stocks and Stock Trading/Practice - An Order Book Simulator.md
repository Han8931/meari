---
created: "2026-12-14"
id: practice-an-order-book-simulator
source: meari-course
study:
  answer: |-
    from typing import List, Optional, Tuple

    class OrderBook:
        def __init__(self, bids: List[Tuple[float, int]], asks: List[Tuple[float, int]]):
            self.bids = sorted(([p, s] for p, s in bids), key=lambda x: -x[0])
            self.asks = sorted(([p, s] for p, s in asks), key=lambda x: x[0])

        def best_bid(self):
            return self.bids[0][0]

        def best_ask(self):
            return self.asks[0][0]

        def spread(self):
            return self.best_ask() - self.best_bid()

        def mid(self):
            return (self.best_ask() + self.best_bid()) / 2

        def spread_pct(self):
            return self.spread() / self.mid()

        def _take_asks(self, qty, limit=None):
            filled, cost = 0, 0.0
            while qty > filled and self.asks and (limit is None or self.asks[0][0] <= limit):
                price, size = self.asks[0]
                take = min(size, qty - filled)
                filled += take
                cost += take * price
                if take == size:
                    self.asks.pop(0)
                else:
                    self.asks[0][1] = size - take
            return filled, (cost / filled if filled else 0.0)

        def market_buy(self, qty):
            return self._take_asks(qty)

        def limit_buy(self, qty, limit):
            filled, avg = self._take_asks(qty, limit)
            rest = qty - filled
            if rest > 0:
                for level in self.bids:
                    if level[0] == limit:
                        level[1] += rest
                        break
                else:
                    self.bids.append([limit, rest])
                    self.bids.sort(key=lambda x: -x[0])
            return filled, avg

    def stop_loss_exit(prices, stop) -> Optional[Tuple[int, float]]:
        for i, p in enumerate(prices):
            if p <= stop:
                return i, p
        return None

    def round_trip_cost(bid, ask, shares):
        return (ask - bid) * shares
  hint: 'Store levels as mutable [price, size] lists. Walking the asks: take min(size, remaining), pop the level when it''s emptied.'
  kind: code
  lang: python
  prompt: |-
    Implement a tiny order book. `bids` and `asks` are lists of `(price, size)`; keep bids sorted by price descending
    and asks ascending.

    1. `OrderBook(bids, asks)` — store sorted copies.
    2. `best_bid()`, `best_ask()`, `spread()`, `mid()`, `spread_pct()` (spread / mid).
    3. `market_buy(qty)` → `(filled_qty, avg_price)`. Consume asks from the best price and remove/decrease levels.
       If the book runs out, fill what's available. The avg price is `0.0` if nothing filled.
    4. `limit_buy(qty, limit)` → `(filled_qty, avg_price)`. Fill only against asks with price `<= limit`.
       Add the unfilled remainder as a bid at `limit` (merge with an existing level at the same price) and keep bids sorted.
    5. `stop_loss_exit(prices, stop)` → `(index, price)` of the first price `<= stop`, or `None` if never triggered.
    6. `round_trip_cost(bid, ask, shares)` → money lost buying `shares` at the ask and selling at the bid.
  starter: |-
    from typing import List, Optional, Tuple

    class OrderBook:
        def __init__(self, bids: List[Tuple[float, int]], asks: List[Tuple[float, int]]):
            raise NotImplementedError

    def stop_loss_exit(prices, stop) -> Optional[Tuple[int, float]]:
        raise NotImplementedError

    def round_trip_cost(bid, ask, shares):
        raise NotImplementedError
  tests:
    - |-
      b = OrderBook([(49.95, 300), (49.98, 200)], [(50.05, 400), (50.02, 100)])
      assert b.best_bid() == 49.98 and b.best_ask() == 50.02
      assert abs(b.spread() - 0.04) < 1e-9 and abs(b.mid() - 50.0) < 1e-9
      assert abs(b.spread_pct() - 0.0008) < 1e-9
      small = OrderBook([(4.00, 100)], [(4.20, 100)])
      assert abs(small.spread_pct() - 0.2 / 4.1) < 1e-12
    - |-
      b = OrderBook([(20.00, 100)], [(20.05, 100), (20.08, 200), (20.15, 500)])
      q, avg = b.market_buy(250)
      assert q == 250 and abs(avg - 20.068) < 1e-9, avg
      assert b.best_ask() == 20.08 and b.asks[0][1] == 50          # 150 of the 200 taken
      q, avg = b.market_buy(10_000)
      assert q == 550 and b.asks == []                              # book exhausted
      assert OrderBook([(1, 1)], []).market_buy(5) == (0, 0.0)
    - |-
      b = OrderBook([(20.00, 100)], [(20.05, 100), (20.08, 200)])
      q, avg = b.limit_buy(250, 20.06)
      assert q == 100 and avg == 20.05
      assert b.best_bid() == 20.06 and b.bids[0][1] == 150          # remainder rests as the new best bid
      q, avg = b.limit_buy(50, 19.90)
      assert q == 0 and avg == 0.0 and [19.90, 50] in b.bids
      assert [p for p, _ in b.bids] == sorted([p for p, _ in b.bids], reverse=True)
      b.limit_buy(25, 20.06)
      assert b.bids[0] == [20.06, 175]                              # merged into the same level
    - |-
      assert stop_loss_exit([100, 97, 93, 91, 95], 90) is None
      assert stop_loss_exit([100, 95, 89.5, 85], 90) == (2, 89.5)
      assert stop_loss_exit([100, 80, 85], 90) == (1, 80)           # gap down: sold well below the stop
      assert abs(round_trip_cost(20.00, 20.05, 100) - 5.0) < 1e-9
subject: Introduction to Stocks and Stock Trading
title: Practice - An Order Book Simulator
---

# Practice: An Order Book Simulator

> Hands-on companion to the whole *Where and How Stocks Trade* module.

An exchange's matching engine is surprisingly simple to sketch. It keeps two
sorted lists:

* **bids** — buy offers, best (highest) price first;
* **asks** — sell offers, best (lowest) price first.

Each level is `(price, size)`.

```text
bids                 asks
49.98 × 200          50.02 × 100   ← best ask
49.95 × 300          50.05 × 400
```

### What you'll build

* **best bid / best ask / spread / mid / spread %** — reading the top of the book.
* **market buy** — "walk" the asks from the best price upward until the quantity
  is filled. Report the average price; the difference from the best ask is
  **slippage**.
* **limit buy** — fill against asks priced **at or below** your limit; any
  unfilled remainder **rests** in the bids at your limit price.
* **stop-loss** — scan a series of prices; the stop triggers at the first price
  at or below the stop level and you sell at **that** price (which may be well
  below the stop if the price gapped down).
* **round-trip cost** — buy at the ask and immediately sell at the bid.

### Analogy: a farmers' market

Sellers stand in a line ordered by price, cheapest first. A shopper who says
"give me 10 kg, whatever the price" buys out the cheapest stall, then the next
one, and so on — paying more per kilo the more they want. That's a market order
walking the book.
