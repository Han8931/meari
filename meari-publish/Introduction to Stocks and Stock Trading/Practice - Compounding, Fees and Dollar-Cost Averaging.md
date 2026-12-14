---
created: "2026-12-14"
id: practice-compounding-fees-and-dollar-cost-averaging
source: meari-course
study:
  answer: |-
    import math

    def future_value(amount, rate, years, fee=0.0):
        return amount * (1 + rate - fee) ** years

    def fee_cost(amount, rate, years, fee):
        return future_value(amount, rate, years) - future_value(amount, rate, years, fee)

    def doubling_time(rate):
        return math.log(2) / math.log(1 + rate)

    def rule_of_72(rate):
        return 72 / (rate * 100)

    def regular_saving(payment, rate, years):
        return sum(payment * (1 + rate) ** (years - k) for k in range(years))

    def cost_drag(cost_per_round_trip, round_trips):
        return 1 - (1 - cost_per_round_trip) ** round_trips

    def dca(amount_per_period, prices):
        shares = sum(amount_per_period / p for p in prices)
        spent = amount_per_period * len(prices)
        return {"shares": shares, "spent": spent, "avg_cost": spent / shares,
                "avg_price": sum(prices) / len(prices)}

    def lump_sum_vs_dca(total, prices):
        lump = total / prices[0] * prices[-1]
        d = dca(total / len(prices), prices)
        return lump, d["shares"] * prices[-1]
  hint: 'DCA: shares = Σ amount/price; avg_cost = spent/shares. Lump sum buys total/prices[0] shares.'
  kind: code
  lang: python
  prompt: |-
    Implement the arithmetic of long-term investing.

    1. `future_value(amount, rate, years, fee=0.0)` → `amount * (1 + rate - fee) ** years`.
    2. `fee_cost(amount, rate, years, fee)` → `future_value` without the fee minus `future_value` with it.
    3. `doubling_time(rate)` → exact years to double, `ln 2 / ln(1+rate)`. `rule_of_72(rate)` → `72 / (rate*100)`.
    4. `regular_saving(payment, rate, years)` → value after `years` of paying `payment` at the start of each year.
    5. `cost_drag(cost_per_round_trip, round_trips)` → the fraction of money lost to costs, `1 - (1-c)**k`.
    6. `dca(amount_per_period, prices)` → dict with `shares`, `spent`, `avg_cost`, `avg_price`.
       You may buy fractional shares.
    7. `lump_sum_vs_dca(total, prices)` → `(lump_value, dca_value)` at the final price, where the lump sum buys
       everything at `prices[0]` and the DCA spreads `total` equally over all the prices.
  starter: |-
    import math

    def future_value(amount, rate, years, fee=0.0):
        raise NotImplementedError

    def fee_cost(amount, rate, years, fee):
        raise NotImplementedError

    def doubling_time(rate):
        raise NotImplementedError

    def rule_of_72(rate):
        raise NotImplementedError

    def regular_saving(payment, rate, years):
        raise NotImplementedError

    def cost_drag(cost_per_round_trip, round_trips):
        raise NotImplementedError

    def dca(amount_per_period, prices):
        raise NotImplementedError

    def lump_sum_vs_dca(total, prices):
        raise NotImplementedError
  tests:
    - |-
      assert abs(future_value(1000, 0.07, 30) - 7612.255) < 0.01
      assert abs(future_value(10000, 0.07, 30, fee=0.0005) - 75060) < 50
      assert abs(future_value(10000, 0.07, 30, fee=0.01) - 57435) < 5
      assert 17_000 < fee_cost(10000, 0.07, 30, 0.01) - fee_cost(10000, 0.07, 30, 0.0005) < 18_500
    - |-
      assert abs(doubling_time(0.07) - 10.24) < 0.01 and abs(rule_of_72(0.07) - 10.2857) < 1e-3
      for r in (0.06, 0.08, 0.10):
          assert abs(doubling_time(r) - rule_of_72(r)) < 0.25          # the rule of thumb is close
      assert abs(regular_saving(100, 0.0, 10) - 1000) < 1e-9
      assert abs(regular_saving(100, 0.10, 2) - (100 * 1.1 ** 2 + 100 * 1.1)) < 1e-9
    - |-
      assert abs(cost_drag(0.002, 1) - 0.002) < 1e-12
      assert abs(cost_drag(0.002, 50) - 0.0953) < 1e-3
      assert abs(cost_drag(0.002, 250) - 0.394) < 1e-3
    - |-
      d = dca(100, [10, 8, 5, 8])
      assert abs(d["shares"] - 55) < 1e-9 and d["spent"] == 400
      assert abs(d["avg_cost"] - 400 / 55) < 1e-12 and d["avg_price"] == 7.75
      import random
      rng = random.Random(1)
      for _ in range(200):
          ps = [rng.uniform(1, 100) for _ in range(rng.randint(2, 12))]
          x = dca(50, ps)
          assert x["avg_cost"] <= x["avg_price"] + 1e-9                  # always true
      lump, dc = lump_sum_vs_dca(1000, [10, 12, 14, 16])
      assert lump > dc                                                  # rising market: lump sum wins
      lump, dc = lump_sum_vs_dca(1000, [10, 6, 8, 10])
      assert dc > lump                                                  # dip then recovery: DCA wins
subject: Introduction to Stocks and Stock Trading
title: Practice - Compounding, Fees and Dollar-Cost Averaging
---

# Practice: Compounding, Fees and Dollar-Cost Averaging

> Hands-on companion to *Investing vs Trading*, *Index Funds and ETFs* and
> *Managing Risk*.

### Compounding

```text
future value      = amount × (1 + r)^years
with yearly fee f = amount × (1 + r − f)^years          (a simple, common approximation)
regular saving    = Σ_{k=0}^{n−1} payment × (1 + r)^(n−k)     (paid at the start of each year)
```

### The rule of 72

Money doubles in roughly `72 / (percent return)` years: 7% → about 10 years.
You'll compare it with the exact answer `ln 2 / ln(1 + r)`.

### Trading costs compound too

If each round trip costs `c` (spread + fees as a fraction), after `k` round trips
you keep `(1 − c)^k` of your money from costs alone.

### Dollar-cost averaging

Investing a fixed amount each period buys more shares when prices are low. The
**average cost** (total spent / shares bought) is always ≤ the plain average of
the prices you bought at. (That's the harmonic-mean ≤ arithmetic-mean
inequality, if you like maths.)

### Analogy

Compounding is a snowball rolling downhill: it grows slowly at first, then
fast, and each push you skip (a fee, a withdrawal) makes it smaller forever.
