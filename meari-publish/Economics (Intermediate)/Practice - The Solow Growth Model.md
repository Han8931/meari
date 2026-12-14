---
created: "2026-12-14"
id: practice-the-solow-growth-model
source: meari-course
study:
  answer: |-
    import math

    def steady_state(s, delta, alpha, A=1.0):
        k = (s * A / delta) ** (1 / (1 - alpha))
        return k, A * k ** alpha

    def simulate(k0, s, delta, alpha, years, A=1.0, g_A=0.0):
        k, out = k0, []
        for _ in range(years + 1):
            y = A * k ** alpha
            out.append(y)
            k = s * y + (1 - delta) * k
            A *= 1 + g_A
        return out

    def growth_rates(series):
        return [b / a - 1 for a, b in zip(series, series[1:])]

    def rule_of_70(pct):
        return 70 / pct

    def doubling_years(pct):
        return math.log(2) / math.log(1 + pct / 100)

    def tfp_growth(gY, gK, gL, alpha):
        return gY - alpha * gK - (1 - alpha) * gL
  hint: Steady state solves s·A·k^α = δ·k. In simulate, record y before updating k.
  kind: code
  lang: python
  prompt: |-
    Implement the Solow model per worker.

    1. `steady_state(s, delta, alpha, A=1.0)` → `(k*, y*)`.
    2. `simulate(k0, s, delta, alpha, years, A=1.0, g_A=0.0)` → a list of y for years 0..years (length years+1).
       Each year compute `y = A*k**alpha`, then update `k = s*y + (1-delta)*k` and `A *= (1 + g_A)`.
    3. `growth_rates(series)` → year-on-year growth rates.
    4. `rule_of_70(pct)` → `70 / pct`. `doubling_years(pct)` → exact `ln 2 / ln(1 + pct/100)`.
    5. `tfp_growth(gY, gK, gL, alpha)` → the residual.
  starter: |-
    import math

    def steady_state(s, delta, alpha, A=1.0):
        raise NotImplementedError

    def simulate(k0, s, delta, alpha, years, A=1.0, g_A=0.0):
        raise NotImplementedError

    def growth_rates(series):
        raise NotImplementedError

    def rule_of_70(pct):
        raise NotImplementedError

    def doubling_years(pct):
        raise NotImplementedError

    def tfp_growth(gY, gK, gL, alpha):
        raise NotImplementedError
  tests:
    - |-
      k, y = steady_state(0.2, 0.05, 1 / 3)
      assert abs(k - 8) < 1e-9 and abs(y - 2) < 1e-9
      k2, y2 = steady_state(0.3, 0.05, 1 / 3)
      assert abs(y2 / y - 1 - 0.2247) < 1e-3                      # +22% level
      ys = simulate(8.0, 0.2, 0.05, 1 / 3, 50)
      assert all(abs(v - 2) < 1e-9 for v in ys)                   # starting at k*: stays there
    - |-
      poor = growth_rates(simulate(1.0, 0.2, 0.05, 1 / 3, 30))
      rich = growth_rates(simulate(6.0, 0.2, 0.05, 1 / 3, 30))
      assert poor[0] > rich[0] > 0                               # convergence: poorer grows faster
      far = simulate(1.0, 0.2, 0.05, 1 / 3, 400)
      assert abs(far[-1] - 2) < 1e-3 and abs(growth_rates(far)[-1]) < 1e-5   # growth dies out
    - |-
      tech = growth_rates(simulate(8.0, 0.2, 0.05, 1 / 3, 400, g_A=0.02))
      assert abs(tech[-1] - (1.02 ** 1.5 - 1)) < 1e-3              # sustained growth from TFP
      assert rule_of_70(2) == 35 and abs(doubling_years(2) - 35.0028) < 1e-3
      assert abs(tfp_growth(0.03, 0.04, 0.01, 0.3) - 0.011) < 1e-12
subject: Economics (Intermediate)
title: Practice - The Solow Growth Model
---

# Practice: The Solow Growth Model

> Hands-on companion to *Economic Growth and Productivity*.

Per worker, with output `y = A·k^α`:

```text
k_next = s·A·k^α + (1 − δ)·k
steady state:  k* = (s·A / δ)^(1 / (1 − α))      y* = A·(k*)^α
```

What you'll discover by simulation:

1. **Convergence.** A poor economy (low k) grows faster than a rich one with the
   same parameters, because each machine adds more when machines are scarce.
2. **Saving raises levels, not growth.** Doubling `s` raises `y*`, but once
   there, growth is zero again.
3. **Only TFP (`A`) growth sustains growth.** Raise `A` by 2% a year and output
   per worker keeps growing, eventually at 2%/(1 − α) a year in this setup.

Also the **rule of 70** (years to double ≈ 70 / growth %) and **growth
accounting**:

```text
TFP growth = output growth − α·capital growth − (1 − α)·labour growth
```
