---
created: "2026-12-14"
id: practice-multipliers-real-rates-and-public-debt
source: meari-course
study:
  answer: |-
    def multiplier(mpc):
        return 1 / (1 - mpc)

    def spending_rounds(initial, mpc, rounds):
        return [initial * mpc ** k for k in range(rounds)]

    def total_effect(initial, mpc, rounds):
        return sum(spending_rounds(initial, mpc, rounds))

    def leaky_mpc(mpc, tax_rate, import_share):
        return mpc * (1 - tax_rate) - import_share

    def real_rate(nominal, infl):
        return (1 + nominal) / (1 + infl) - 1

    def debt_path(d0, r, g, primary_surplus, years):
        path = [d0]
        for _ in range(years):
            path.append(path[-1] * (1 + r) / (1 + g) - primary_surplus)
        return path

    def stabilizing_surplus(d, r, g):
        return d * (r - g) / (1 + g)

    def next_debt(debt, deficit):
        return debt + deficit
  hint: 'debt_path: d = d * (1 + r) / (1 + g) - surplus, repeated. Setting d_next = d and solving gives the stabilizing surplus.'
  kind: code
  lang: python
  prompt: |-
    Implement fiscal and monetary arithmetic.

    1. `multiplier(mpc)` → `1 / (1 - mpc)`.
    2. `spending_rounds(initial, mpc, rounds)` → a list of each round's spending: `initial, initial*mpc, ...` (`rounds` items).
    3. `total_effect(initial, mpc, rounds)` → the sum of `spending_rounds`.
    4. `leaky_mpc(mpc, tax_rate, import_share)` → `mpc * (1 - tax_rate) - import_share`.
    5. `real_rate(nominal, infl)` → exact Fisher.
    6. `debt_path(d0, r, g, primary_surplus, years)` → a list of `years + 1` ratios starting with `d0`.
    7. `stabilizing_surplus(d, r, g)` → the primary surplus that keeps `d` unchanged.
    8. `next_debt(debt, deficit)` → `debt + deficit` (a surplus is a negative deficit).
  starter: |-
    def multiplier(mpc):
        raise NotImplementedError

    def spending_rounds(initial, mpc, rounds):
        raise NotImplementedError

    def total_effect(initial, mpc, rounds):
        raise NotImplementedError

    def leaky_mpc(mpc, tax_rate, import_share):
        raise NotImplementedError

    def real_rate(nominal, infl):
        raise NotImplementedError

    def debt_path(d0, r, g, primary_surplus, years):
        raise NotImplementedError

    def stabilizing_surplus(d, r, g):
        raise NotImplementedError

    def next_debt(debt, deficit):
        raise NotImplementedError
  tests:
    - |-
      assert abs(multiplier(0.8) - 5) < 1e-12
      r = spending_rounds(10, 0.8, 4)
      assert [round(x, 4) for x in r] == [10, 8, 6.4, 5.12]
      assert abs(total_effect(10, 0.8, 200) - 50) < 1e-6                 # the loop converges to the formula
      assert total_effect(10, 0.8, 5) < 50
    - |-
      m = leaky_mpc(0.8, 0.25, 0.2)
      assert abs(m - 0.4) < 1e-12 and abs(multiplier(m) - 1 / 0.6) < 1e-12   # leakages shrink the multiplier
      assert abs(real_rate(0.05, 0.03) - 0.0194175) < 1e-6
      assert real_rate(0.05, 0.06) < 0
    - |-
      p = debt_path(1.0, 0.05, 0.02, 0.0, 1)
      assert abs(p[1] - 1.0294118) < 1e-6
      p = debt_path(1.0, 0.02, 0.05, 0.0, 10)
      assert all(b < a for a, b in zip(p, p[1:]))                         # g > r: the ratio falls by itself
      s = stabilizing_surplus(1.0, 0.05, 0.02)
      q = debt_path(1.0, 0.05, 0.02, s, 20)
      assert all(abs(x - 1.0) < 1e-12 for x in q)
      assert next_debt(1000, 50) == 1050 and next_debt(1000, -30) == 970
subject: Introduction to Economics
title: Practice - Multipliers, Real Rates and Public Debt
---

# Practice: Multipliers, Real Rates and Public Debt

> Hands-on companion to *Money and Monetary Policy* and *Fiscal Policy and
> Government Budgets*.

### The multiplier as a loop

Rather than trusting the formula `1 / (1 − MPC)`, you'll **simulate** the
ripples: each round, recipients spend `MPC` of what they received. Summing the
rounds converges to the formula, and the code shows why.

Leakages make it smaller. If a share `t` goes to taxes and a share `m` to
imports, only `MPC × (1 − t) − m` of each dollar is spent again at home.

### Real interest rates (Fisher)

```text
real = (1 + nominal) / (1 + inflation) − 1
```

### Debt dynamics

The debt-to-GDP ratio `d` changes each year as:

```text
d_next = d × (1 + r) / (1 + g) − primary_surplus
```

Here `r` is the interest rate on the debt, `g` nominal GDP growth, and the
primary surplus is revenue minus non-interest spending, as a share of GDP. If
`r > g`, debt snowballs unless the government runs a primary surplus. You'll
compute the surplus needed to keep the ratio **stable**:
`d × (r − g) / (1 + g)`.

### Analogy

The multiplier is a rumour passing through a crowd, where each person only
repeats part of it. Debt dynamics is a snowball, which grows with interest and
shrinks as the hill (the economy) gets bigger.
