---
created: "2026-12-14"
id: practice-utility-maximization
source: meari-course
study:
  answer: |-
    def utility(x, y, a):
        return x ** a * y ** (1 - a)

    def optimum(a, income, px, py):
        return a * income / px, (1 - a) * income / py

    def grid_optimum(a, income, px, py, step):
        best, x = None, 0.0
        while px * x <= income + 1e-12:
            y = max(0.0, (income - px * x) / py)
            u = utility(x, y, a)
            if best is None or u > best[0]:
                best = (u, x, y)
            x += step
        return best[1], best[2]

    def mu_per_dollar(x, y, a, px, py):
        u = utility(x, y, a)
        return a * u / x / px, (1 - a) * u / y / py

    def demand_curve(a, income, prices):
        return [optimum(a, income, p, 1)[0] for p in prices]

    def slutsky(a, income, px_old, px_new, py):
        x_old = optimum(a, income, px_old, py)[0]
        comp = income + (px_new - px_old) * x_old
        x_comp = optimum(a, comp, px_new, py)[0]
        x_new = optimum(a, income, px_new, py)[0]
        return x_comp - x_old, x_new - x_comp
  hint: 'Cobb-Douglas spends the fraction a of income on x: x* = a·I/px. For Slutsky, first compute x_old, then the compensated income.'
  kind: code
  lang: python
  prompt: |-
    Implement a Cobb-Douglas consumer with `U = x**a * y**(1-a)` and 0 < a < 1.

    1. `utility(x, y, a)`.
    2. `optimum(a, income, px, py)` → `(x*, y*)` from the formula.
    3. `grid_optimum(a, income, px, py, step)` → the best `(x, y)` among bundles that spend all income, trying
       `x = 0, step, 2*step, ...` up to `income/px` with `y = (income - px*x)/py`.
    4. `mu_per_dollar(x, y, a, px, py)` → `(MUx/px, MUy/py)`, with `MUx = a*U/x` and `MUy = (1-a)*U/y`.
    5. `demand_curve(a, income, prices)` → the list of x* for each px in `prices`.
    6. `slutsky(a, income, px_old, px_new, py)` → `(substitution, income_effect)` changes in x. Compensated income
       `= income + (px_new - px_old) * x_old`. Substitution = x at the new price with compensated income − x_old.
       Income effect = x at the new price with the original income − x at the new price with compensated income.
  starter: |-
    def utility(x, y, a):
        raise NotImplementedError

    def optimum(a, income, px, py):
        raise NotImplementedError

    def grid_optimum(a, income, px, py, step):
        raise NotImplementedError

    def mu_per_dollar(x, y, a, px, py):
        raise NotImplementedError

    def demand_curve(a, income, prices):
        raise NotImplementedError

    def slutsky(a, income, px_old, px_new, py):
        raise NotImplementedError
  tests:
    - |-
      assert optimum(0.5, 100, 2, 5) == (25.0, 10.0)
      x, y = grid_optimum(0.5, 100, 2, 5, 0.25)
      assert abs(x - 25) <= 0.25 and abs(2 * x + 5 * y - 100) < 1e-9
      a, b = mu_per_dollar(25, 10, 0.5, 2, 5)
      assert abs(a - b) < 1e-12 and abs(a - 0.158113883) < 1e-8
      a, b = mu_per_dollar(30, 8, 0.5, 2, 5)
      assert a < b                                             # too much x: move a dollar to y
    - |-
      d = demand_curve(0.3, 120, [1, 2, 3, 4])
      assert d == [36.0, 18.0, 12.0, 9.0]                     # downward sloping
      assert all(b < a for a, b in zip(d, d[1:]))
      assert abs(utility(4, 9, 0.5) - 6) < 1e-12
    - |-
      s, i = slutsky(0.5, 100, 2, 4, 5)
      x_old, x_new = 25.0, 12.5
      assert abs((s + i) - (x_new - x_old)) < 1e-12            # the two effects add up to the total change
      assert s < 0 and i < 0                                    # a normal good: both effects lower x
      assert abs(s + 6.25) < 1e-12 and abs(i + 6.25) < 1e-12
subject: Economics (Intermediate)
title: Practice - Utility Maximization
---

# Practice: Utility Maximization

> Hands-on companion to *Utility, Indifference Curves, and Consumer Choice*.

You'll solve the consumer's problem two ways and check that they agree.

**1. Brute force.** Try every affordable bundle on a grid and keep the one with
the highest utility. It is slow but needs no theory.

**2. Theory.** For Cobb-Douglas utility `U = x^a · y^(1−a)`, the optimum spends
the share `a` of income on x:

```text
x* = a·I / px         y* = (1 − a)·I / py
```

At the optimum the **marginal utility per dollar** is equal for both goods,
which is the same as `MRS = px / py`:

```text
MUx = a · U / x       MUy = (1 − a) · U / y       MRS = MUx / MUy
```

You'll also trace a **demand curve** (x* at several prices) and split a price
change into substitution and income effects, using the Slutsky
compensation: give the consumer just enough extra income to afford the **old**
bundle at the new prices.

### Analogy

Brute force is tasting every dish on the menu. Theory is knowing that you
always spend half your budget on starters. Both should lead to the same dinner.
