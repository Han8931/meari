---
created: "2026-12-14"
id: practice-building-an-indicator-dashboard
source: meari-course
study:
  answer: |-
    def pmi(better_pct, same_pct, worse_pct):
        if abs(better_pct + same_pct + worse_pct - 100) > 1e-6:
            raise ValueError("shares must sum to 100")
        return better_pct + 0.5 * same_pct

    def yoy(series):
        return (series[-1] / series[-13] - 1) * 100

    def annualized_3m(series):
        return ((series[-1] / series[-4]) ** 4 - 1) * 100

    def revisions(estimates):
        return estimates[-1] - estimates[0]

    def moving_avg_change(series, n=4):
        return sum(series[-n:]) / n - sum(series[-2 * n:-n]) / n

    def _vote(x):
        return 1 if x > 0 else (-1 if x < 0 else 0)

    def signal_board(pmi_value, spread, claims, gdp_growth):
        board = {"pmi": _vote(pmi_value - 50), "curve": _vote(spread),
                 "claims": -_vote(moving_avg_change(claims)), "gdp": _vote(gdp_growth)}
        board["total"] = sum(board.values())
        return board
  hint: yoy compares series[-1] with series[-13]; the 3-month annualized rate compares series[-1] with series[-4].
  kind: code
  lang: python
  prompt: |-
    Implement indicator calculations. Percentages are in percent units (55 means 55).

    1. `pmi(better_pct, same_pct, worse_pct)` → `better + 0.5*same`. Raise `ValueError` if the three don't sum to 100
       (tolerance 1e-6).
    2. `yoy(series)` → percent change of the last value against the value 12 positions earlier.
    3. `annualized_3m(series)` → `((last / series[-4]) ** 4 - 1) * 100`.
    4. `revisions(estimates)` → `estimates[-1] - estimates[0]`.
    5. `moving_avg_change(series, n=4)` → the average of the last n values minus the average of the n before those.
    6. `signal_board(pmi_value, spread, claims, gdp_growth)` → dict `{name: vote}` with keys `pmi`, `curve`, `claims`
       and `gdp`, plus `"total"`. Claims votes +1 if `moving_avg_change(claims)` < 0 and −1 if > 0.
  starter: |-
    def pmi(better_pct, same_pct, worse_pct):
        raise NotImplementedError

    def yoy(series):
        raise NotImplementedError

    def annualized_3m(series):
        raise NotImplementedError

    def revisions(estimates):
        raise NotImplementedError

    def moving_avg_change(series, n=4):
        raise NotImplementedError

    def signal_board(pmi_value, spread, claims, gdp_growth):
        raise NotImplementedError
  tests:
    - |-
      assert pmi(30, 50, 20) == 55 and pmi(20, 50, 30) == 45
      try:
          pmi(30, 50, 30)
      except ValueError:
          pass
      else:
          raise AssertionError("shares must sum to 100")
    - |-
      s = [100 + 0.25 * i for i in range(13)]
      assert abs(yoy(s) - 3.0) < 1e-9
      q = [100.0] * 9 + [102.0, 102.5, 102.8, 103.0]
      assert abs(annualized_3m(q) - ((103 / 102) ** 4 - 1) * 100) < 1e-9 and abs(annualized_3m(q) - 3.98) < 0.01
      assert revisions([150, 120, 90]) == -60
    - |-
      claims = [210, 212, 208, 210, 230, 240, 245, 250]
      assert moving_avg_change(claims) == 31.25
      b = signal_board(48.5, -0.4, claims, 0.3)
      assert b == {"pmi": -1, "curve": -1, "claims": -1, "gdp": 1, "total": -2}
      good = signal_board(54, 0.8, list(reversed(claims)), 0.6)
      assert good["total"] == 4
subject: Economics (Intermediate)
title: Practice - Building an Indicator Dashboard
---

# Practice: Building an Indicator Dashboard

> Hands-on companion to *Reading Advanced Economic Indicators*.

You'll turn raw data into the numbers analysts quote:

```text
PMI (diffusion index)   = % better + 0.5 × % same
year-over-year %        = x_t / x_{t−12} − 1          (monthly data)
3-month annualized %    = (x_t / x_{t−3})^4 − 1
revision                = latest estimate − first estimate
```

### Triangulation

Indicators disagree, so analysts combine them. You'll build a simple **signal
board**, where each indicator votes +1 (expansion), −1 (contraction) or 0:

| Indicator | +1 when | −1 when |
|---|---|---|
| PMI | > 50 | < 50 |
| Yield spread (10y − 2y) | > 0 | < 0 |
| Jobless claims (4-week avg change) | falling | rising |
| Real GDP growth | > 0 | < 0 |

The sum is a crude but honest summary of what the data agree on.

### Analogy

A single indicator is one witness. Several independent witnesses telling the
same story are much more convincing, and a mixed story is itself
information.
