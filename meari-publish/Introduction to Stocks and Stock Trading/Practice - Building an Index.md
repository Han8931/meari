---
created: "2026-12-14"
id: practice-building-an-index
source: meari-course
study:
  answer: |-
    def price_weighted(prices, divisor):
        return sum(prices) / divisor

    def adjust_divisor(new_prices, old_level):
        return sum(new_prices) / old_level

    def _cap(stocks):
        return sum(p * s for p, s in stocks.values())

    def cap_weights(stocks):
        total = _cap(stocks)
        return {k: p * s / total for k, (p, s) in stocks.items()}

    def cap_weighted_level(stocks_now, stocks_base, base_level=100.0):
        return base_level * _cap(stocks_now) / _cap(stocks_base)

    def index_returns(before, after):
        names = list(before)
        pw = sum(after[k][0] for k in names) / sum(before[k][0] for k in names) - 1
        cw = _cap(after) / _cap(before) - 1
        ew = sum(after[k][0] / before[k][0] - 1 for k in names) / len(names)
        return {"price": pw, "cap": cw, "equal": ew}

    def split_stock(stocks, name, n):
        out = dict(stocks)
        p, s = stocks[name]
        out[name] = (p / n, s * n)
        return out
  hint: Cap-weighted anything is Σ price×shares; the price-weighted return is just Σ new prices / Σ old prices − 1.
  kind: code
  lang: python
  prompt: |-
    Implement three index methods. Stocks are dicts `{name: (price, shares)}`.

    1. `price_weighted(prices, divisor)` → `sum(prices) / divisor` (`prices` is a list).
    2. `adjust_divisor(new_prices, old_level)` → `sum(new_prices) / old_level`.
    3. `cap_weights(stocks)` → `{name: weight}` summing to 1.
    4. `cap_weighted_level(stocks_now, stocks_base, base_level=100.0)`.
    5. `index_returns(before, after)` → dict with keys `"price"`, `"cap"`, `"equal"`: the one-period return under each
       method. `before` and `after` map name → `(price, shares)`, and shares are the same in both.
       Use divisor 1 for the price-weighted return.
    6. `split_stock(stocks, name, n)` → a new dict with that stock's price divided by `n` and its shares multiplied by `n`.
  starter: |-
    def price_weighted(prices, divisor):
        raise NotImplementedError

    def adjust_divisor(new_prices, old_level):
        raise NotImplementedError

    def cap_weights(stocks):
        raise NotImplementedError

    def cap_weighted_level(stocks_now, stocks_base, base_level=100.0):
        raise NotImplementedError

    def index_returns(before, after):
        raise NotImplementedError

    def split_stock(stocks, name, n):
        raise NotImplementedError
  tests:
    - |-
      before = {"A": (100.0, 1e9), "B": (10.0, 50e9)}
      after = {"A": (110.0, 1e9), "B": (10.0, 50e9)}
      r = index_returns(before, after)
      assert abs(r["price"] - 10 / 110) < 1e-12
      assert abs(r["cap"] - 10e9 / 600e9) < 1e-12
      assert abs(r["equal"] - 0.05) < 1e-12
      w = cap_weights(before)
      assert abs(w["A"] - 1 / 6) < 1e-12 and abs(sum(w.values()) - 1) < 1e-12
    - |-
      prices = [100.0, 50.0, 30.0]
      level = price_weighted(prices, 0.5)
      assert level == 360.0
      new_prices = [50.0, 50.0, 30.0]                     # first stock splits 2-for-1
      d2 = adjust_divisor(new_prices, level)
      assert abs(price_weighted(new_prices, d2) - level) < 1e-12   # no jump on the split day
    - |-
      base = {"A": (100.0, 1e9), "B": (10.0, 50e9)}
      assert cap_weighted_level(base, base) == 100.0
      s = split_stock(base, "A", 4)
      assert s["A"] == (25.0, 4e9) and base["A"] == (100.0, 1e9)   # original untouched
      assert abs(cap_weighted_level(s, base) - 100.0) < 1e-9        # cap-weighting is unaffected by splits
      now = {"A": (110.0, 1e9), "B": (11.0, 50e9)}
      assert abs(cap_weighted_level(now, base) - 110.0) < 1e-9
subject: Introduction to Stocks and Stock Trading
title: Practice - Building an Index
---

# Practice: Building an Index

> Hands-on companion to *Indexes and the Overall Market*.

### Price-weighted (Dow-style)

```text
level = Σ prices / divisor
```

When a member splits, its price drops but nothing economic happened, so the
divisor is changed to keep the level the same:

```text
new divisor = Σ new prices / old level
```

### Market-cap-weighted (S&P-style)

```text
level_t = base_level × Σ (price_t × shares) / Σ (price_0 × shares)
```

Each company's **weight** is its market cap divided by the total. A split changes
price and shares together, so nothing needs adjusting.

### Equal-weighted

Each member counts the same: the index return is the plain average of the
members' returns.

### The worked example to reproduce

A at \$100 with 1B shares rises 10%; B at \$10 with 50B shares is flat:
price-weighted +9.1%, cap-weighted +1.7%, equal-weighted +5%.

### Analogy

Three ways to compute "how the class did": average the raw scores of the
loudest students (price-weighted), weight by how many credits each student takes
(cap-weighted), or count every student equally (equal-weighted). Same class,
three different stories.
