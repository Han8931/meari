---
created: "2026-12-14"
id: practice-returns-volatility-and-drawdowns
source: meari-course
study:
  answer: |-
    import math, statistics

    def returns(prices):
        return [b / a - 1 for a, b in zip(prices, prices[1:])]

    def cumulative_return(prices):
        return prices[-1] / prices[0] - 1

    def volatility(rets):
        return statistics.pstdev(rets)

    def annualised_vol(rets, periods=252):
        return volatility(rets) * math.sqrt(periods)

    def drawdowns(prices):
        out, peak = [], prices[0]
        for p in prices:
            peak = max(peak, p)
            out.append(p / peak - 1)
        return out

    def max_drawdown(prices):
        return min(drawdowns(prices))

    def recovery_needed(dd):
        return 1 / (1 + dd) - 1

    def classify(dd):
        if dd <= -0.20:
            return "bear market"
        if dd <= -0.10:
            return "correction"
        return "normal"
  hint: 'For drawdowns keep a running peak: peak = max(peak, p); drawdown = p / peak - 1.'
  kind: code
  lang: python
  prompt: |-
    Implement return and risk measures for a price series (a list of positive floats).

    1. `returns(prices)` → list of `p[t]/p[t-1] - 1` (one shorter than prices).
    2. `cumulative_return(prices)`.
    3. `volatility(rets)` → population standard deviation (use `statistics.pstdev`). `annualised_vol(rets, periods=252)`.
    4. `drawdowns(prices)` → list of `p_t / running_max - 1` (same length as prices, first is 0.0).
    5. `max_drawdown(prices)` → the minimum of `drawdowns` (a number ≤ 0).
    6. `recovery_needed(dd)` → gain needed to recover from drawdown `dd`.
    7. `classify(dd)` → `"bear market"` if `dd <= -0.20`, `"correction"` if `dd <= -0.10`, else `"normal"`.
  starter: |-
    import math, statistics

    def returns(prices):
        raise NotImplementedError

    def cumulative_return(prices):
        raise NotImplementedError

    def volatility(rets):
        raise NotImplementedError

    def annualised_vol(rets, periods=252):
        raise NotImplementedError

    def drawdowns(prices):
        raise NotImplementedError

    def max_drawdown(prices):
        raise NotImplementedError

    def recovery_needed(dd):
        raise NotImplementedError

    def classify(dd):
        raise NotImplementedError
  tests:
    - |-
      r = returns([100, 110, 99])
      assert abs(r[0] - 0.10) < 1e-12 and abs(r[1] + 0.10) < 1e-12
      assert abs(cumulative_return([100, 110, 99]) + 0.01) < 1e-12     # +10% then -10% is a LOSS
    - |-
      import math
      assert volatility([0.01, -0.01, 0.01, -0.01]) == 0.01
      assert abs(annualised_vol([0.01, -0.01]) - 0.01 * math.sqrt(252)) < 1e-12
    - |-
      p = [100, 120, 90, 60, 130, 117]
      dd = drawdowns(p)
      assert dd[0] == 0.0 and dd[1] == 0.0 and abs(dd[3] + 0.5) < 1e-12 and dd[4] == 0.0
      assert abs(dd[5] + 0.1) < 1e-12
      assert abs(max_drawdown(p) + 0.5) < 1e-12
      assert abs(recovery_needed(-0.5) - 1.0) < 1e-12 and abs(recovery_needed(-0.2) - 0.25) < 1e-12
    - |-
      assert classify(-0.25) == "bear market" and classify(-0.2) == "bear market"
      assert classify(-0.12) == "correction" and classify(-0.05) == "normal"
      import random
      rng = random.Random(0)
      prices = [100.0]
      for _ in range(2000):
          prices.append(prices[-1] * (1 + rng.gauss(0.0003, 0.01)))
      v = annualised_vol(returns(prices))
      assert 0.14 < v < 0.18, v                                         # simulated ≈ 1% daily ≈ 16% a year
      assert max_drawdown(prices) <= 0 and len(drawdowns(prices)) == len(prices)
subject: Introduction to Stocks and Stock Trading
title: Practice - Returns, Volatility and Drawdowns
---

# Practice: Returns, Volatility and Drawdowns

> Hands-on companion to *Bull Markets, Bear Markets, and Volatility*.

Given a list of daily closing prices, a handful of numbers summarise the ride:

```text
return_t        = p_t / p_{t−1} − 1
cumulative      = p_last / p_first − 1
volatility      = standard deviation of daily returns   (population std)
annualised vol  = daily vol × √252
drawdown_t      = p_t / max(p_0..p_t) − 1          (≤ 0)
max drawdown    = the most negative drawdown
```

### Analogy: a boat on waves

**Return** is how far the boat travelled; **volatility** is how much it rocked
along the way; **drawdown** is how far it sank below its highest point on the
waves. Two boats can arrive at the same place — one smoothly, one after nearly
capsizing.

### Recovery maths

After a drawdown `d` (e.g. −0.5), the gain needed to recover is `1/(1+d) − 1`
(+100% for −50%). You'll write that too, and label each drawdown episode as
"correction" (≤ −10%) or "bear market" (≤ −20%).
