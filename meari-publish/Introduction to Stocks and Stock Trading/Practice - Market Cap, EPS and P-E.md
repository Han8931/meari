---
created: "2026-12-14"
id: practice-market-cap-eps-and-p-e
source: meari-course
study:
  answer: |-
    def market_cap(price, shares):
        return price * shares

    def eps(earnings, shares):
        return earnings / shares

    def pe(price, eps_value):
        if eps_value <= 0:
            return None
        return price / eps_value

    def earnings_yield(price, eps_value):
        return eps_value / price

    def split(price, shares, n):
        return price / n, shares * n

    def enterprise_value(market_cap_value, debt, cash):
        return market_cap_value + debt - cash

    def cheapest_by_pe(companies):
        rows = []
        for c in companies:
            e = eps(c["earnings"], c["shares"])
            ratio = pe(c["price"], e)
            if ratio is not None:
                rows.append((ratio, c["name"]))
        return [name for _, name in sorted(rows)]

    def price_after(price, old_eps, new_eps, new_pe=None):
        multiple = price / old_eps if new_pe is None else new_pe
        return multiple * new_eps

    def decompose_move(old_price, old_eps, new_price, new_eps):
        e = new_eps / old_eps - 1
        m = (new_price / new_eps) / (old_price / old_eps) - 1
        return e, m
  hint: 'price_after: keep the old multiple price/old_eps unless new_pe is given, then multiply by new_eps.'
  kind: code
  lang: python
  prompt: |-
    Implement valuation basics.

    1. `market_cap(price, shares)`, `eps(earnings, shares)`.
    2. `pe(price, eps_value)` → `price / eps`, or `None` if `eps_value <= 0`.
    3. `earnings_yield(price, eps_value)` → `eps / price`.
    4. `split(price, shares, n)` → `(new_price, new_shares)` for an n-for-1 split.
    5. `enterprise_value(market_cap_value, debt, cash)`.
    6. `cheapest_by_pe(companies)` — `companies` is a list of dicts with keys `name`, `price`, `earnings`, `shares`.
       Return the names of companies with positive earnings sorted by P/E ascending. Leave out the loss-makers.
    7. `price_after(price, old_eps, new_eps, new_pe=None)` — the new price if investors keep the same P/E
       (when `new_pe` is None) or switch to `new_pe`.
    8. `decompose_move(old_price, old_eps, new_price, new_eps)` → `(earnings_effect, multiple_effect)`, as fractions, where
       `earnings_effect = new_eps/old_eps - 1` and `multiple_effect = (new_price/new_eps) / (old_price/old_eps) - 1`.
       It holds that `(1+e)*(1+m) = new_price/old_price`.
  starter: |-
    def market_cap(price, shares):
        raise NotImplementedError

    def eps(earnings, shares):
        raise NotImplementedError

    def pe(price, eps_value):
        raise NotImplementedError

    def earnings_yield(price, eps_value):
        raise NotImplementedError

    def split(price, shares, n):
        raise NotImplementedError

    def enterprise_value(market_cap_value, debt, cash):
        raise NotImplementedError

    def cheapest_by_pe(companies):
        raise NotImplementedError

    def price_after(price, old_eps, new_eps, new_pe=None):
        raise NotImplementedError

    def decompose_move(old_price, old_eps, new_price, new_eps):
        raise NotImplementedError
  tests:
    - |-
      assert market_cap(5, 10_000_000_000) == 50_000_000_000
      assert market_cap(500, 1_000_000) == 500_000_000
      assert eps(100_000_000, 50_000_000) == 2.0 and pe(40, 2.0) == 20.0
      assert pe(40, 0) is None and pe(40, -1.5) is None
      assert abs(earnings_yield(40, 2.0) - 0.05) < 1e-12
    - |-
      p, s = split(600, 10_000_000, 3)
      assert (p, s) == (200.0, 30_000_000) and market_cap(p, s) == market_cap(600, 10_000_000)
      assert enterprise_value(1_000, 300, 100) == 1_200
    - |-
      cos = [
        {"name": "X", "price": 90, "earnings": 450e6, "shares": 100e6},
        {"name": "Y", "price": 30, "earnings": 600e6, "shares": 200e6},
        {"name": "Z", "price": 12, "earnings": -50e6, "shares": 10e6},
        {"name": "W", "price": 50, "earnings": 200e6, "shares": 50e6},
      ]
      assert cheapest_by_pe(cos) == ["Y", "W", "X"]          # P/E 10, 12.5, 20; Z loses money
    - |-
      assert abs(price_after(40, 2.0, 1.8) - 36.0) < 1e-9
      assert abs(price_after(40, 2.0, 1.8, new_pe=18) - 32.4) < 1e-9
      e, m = decompose_move(40, 2.0, 32.4, 1.8)
      assert abs(e + 0.10) < 1e-12 and abs(m + 0.10) < 1e-12
      assert abs((1 + e) * (1 + m) - 32.4 / 40) < 1e-12
subject: Introduction to Stocks and Stock Trading
title: Practice - Market Cap, EPS and P-E
---

# Practice: Market Cap, EPS and P/E

> Hands-on companion to *Market Capitalization and Share Price*, *Valuation
> Basics* and *What Moves a Stock's Price*.

```text
market cap       = price × shares outstanding
EPS              = earnings / shares outstanding
P/E              = price / EPS
earnings yield   = EPS / price
implied price    = P/E multiple × EPS
after an n-for-1 split:  price / n,  shares × n,  market cap unchanged
enterprise value = market cap + debt − cash
```

### The two levers of a stock's price

`price = P/E × EPS`, so a price can move because **earnings change** or because the
**multiple investors are willing to pay changes** (mood, interest rates, growth
expectations). In the exercise you'll split a price move into these two parts —
the same way professional analysts explain a stock's year.

### A note on negative earnings

P/E is meaningless for a loss-making company (a negative P/E isn't "cheap"). Real
data sites show "n/a". Your function should return `None` in that case rather
than a misleading number.
