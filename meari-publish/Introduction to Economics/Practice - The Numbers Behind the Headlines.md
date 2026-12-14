---
created: "2026-12-14"
id: practice-the-numbers-behind-the-headlines
source: meari-course
study:
  answer: |-
    def bp_to_pct(bp):
        return bp / 100

    def mortgage_payment(loan, annual_pct, years):
        n = years * 12
        r = annual_pct / 100 / 12
        if r == 0:
            return loan / n
        return loan * r / (1 - (1 + r) ** -n)

    def annualize_quarterly(q_pct):
        return ((1 + q_pct / 100) ** 4 - 1) * 100

    def technical_recession(growth_pcts):
        return any(a < 0 and b < 0 for a, b in zip(growth_pcts, growth_pcts[1:]))

    def sahm_triggered(unemployment):
        avgs = [sum(unemployment[i - 2:i + 1]) / 3 for i in range(2, len(unemployment))]
        if len(avgs) < 2:
            return False
        prev = avgs[-13:-1]
        return avgs[-1] - min(prev) >= 0.5 - 1e-9

    def curve_inverted(y10, y2):
        return y10 - y2 < 0

    def fx_moves(old, new):
        return (new / old - 1) * 100, (old / new - 1) * 100

    def dollar_return(local_return_pct, old_rate, new_rate):
        return ((1 + local_return_pct / 100) * old_rate / new_rate - 1) * 100

    def won_revenue(usd, rate):
        return usd * rate
  hint: 'Sahm: build the list of 3-month averages; compare the last one with min(avgs[-13:-1]).'
  kind: code
  lang: python
  prompt: |-
    Implement headline arithmetic. Rates are in PERCENT here, as headlines print them (4.5 means 4.5%).

    1. `bp_to_pct(bp)` → percentage points (25 → 0.25).
    2. `mortgage_payment(loan, annual_pct, years)` → monthly payment. Handle `annual_pct == 0` (loan / months).
    3. `annualize_quarterly(q_pct)` → annualized percent: `((1 + q/100)**4 - 1) * 100`.
    4. `technical_recession(growth_pcts)` → True if any two consecutive quarters are both negative.
    5. `sahm_triggered(unemployment)` → for a monthly list of unemployment rates, compute 3-month averages (from the
       third month on). Return True if the latest average is ≥ 0.5 above the minimum of the previous 12 averages
       (or as many as exist, at least 1). Return False if there are fewer than 2 averages.
    6. `curve_inverted(y10, y2)` → True if `y10 - y2 < 0`.
    7. `fx_moves(old, new)` → `(dollar_pct, won_pct)` for a won-per-dollar rate moving from `old` to `new`.
    8. `dollar_return(local_return_pct, old_rate, new_rate)` → the percent return in dollars of a won asset.
    9. `won_revenue(usd, rate)` → `usd * rate`.
  starter: |-
    def bp_to_pct(bp):
        raise NotImplementedError

    def mortgage_payment(loan, annual_pct, years):
        raise NotImplementedError

    def annualize_quarterly(q_pct):
        raise NotImplementedError

    def technical_recession(growth_pcts):
        raise NotImplementedError

    def sahm_triggered(unemployment):
        raise NotImplementedError

    def curve_inverted(y10, y2):
        raise NotImplementedError

    def fx_moves(old, new):
        raise NotImplementedError

    def dollar_return(local_return_pct, old_rate, new_rate):
        raise NotImplementedError

    def won_revenue(usd, rate):
        raise NotImplementedError
  tests:
    - |-
      assert bp_to_pct(25) == 0.25 and bp_to_pct(50) == 0.5
      a, b = mortgage_payment(300_000, 6.0, 30), mortgage_payment(300_000, 6.25, 30)
      assert abs(a - 1798.65) < 0.01 and abs(b - 1847.15) < 0.01
      assert mortgage_payment(120_000, 0, 10) == 1000
    - |-
      assert abs(annualize_quarterly(0.4) - 1.6096) < 1e-3
      assert technical_recession([0.5, -0.1, 0.2, -0.3]) is False
      assert technical_recession([0.5, -0.1, -0.2, 0.3]) is True
      assert curve_inverted(4.0, 4.5) and not curve_inverted(4.5, 4.0)
    - |-
      calm = [4.0] * 15
      assert sahm_triggered(calm) is False
      rising = [3.5] * 12 + [3.8, 4.0, 4.3]
      assert sahm_triggered(rising) is True                              # latest avg 4.033 vs low 3.5
      assert sahm_triggered([3.5] * 12 + [3.6, 3.7, 3.8]) is False       # +0.2: not yet
      assert sahm_triggered([4.0, 4.1, 4.2]) is False                     # only one average
    - |-
      d, w = fx_moves(1300, 1400)
      assert abs(d - 7.6923) < 1e-3 and abs(w + 7.1429) < 1e-3
      assert abs(dollar_return(10, 1300, 1400) - 2.1429) < 1e-3
      assert won_revenue(1_000_000, 1400) - won_revenue(1_000_000, 1300) == 100_000_000
subject: Introduction to Economics
title: Practice - The Numbers Behind the Headlines
---

# Practice: The Numbers Behind the Headlines

> Hands-on companion to the whole *Reading the Economic News* module, including
> the Korean-market lessons.

Most headlines hide a small calculation. You'll write each one once, so you
can do them in your head next time:

| Headline | Calculation |
|---|---|
| "Fed raises rates 25 bp" | bp → percentage points; the new mortgage payment |
| "Economy grew 0.4% last quarter" | annualize; was there a technical recession? |
| "Unemployment ticks up" | the Sahm-rule check |
| "Yield curve inverts" | 10-year minus 2-year spread < 0 |
| "Won falls to 1,400" | % change of the won vs % change of the dollar |
| "KOSPI +10% this year" | a dollar-based investor's return after the won moved |
| "Exports rebound" | won revenue of dollar sales at a new exchange rate |

### The mortgage formula

```text
payment = L × r / (1 − (1 + r)^−n)      r = annual rate / 12, n = months
```

### The Sahm rule (simplified)

Take the 3-month moving average of the unemployment rate. If its latest value
is at least **0.5 percentage points** above the **lowest** 3-month average of
the previous 12 months, the rule is triggered.
