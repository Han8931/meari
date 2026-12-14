---
created: "2026-12-14"
id: practice-elasticity-and-revenue
source: meari-course
study:
  answer: |-
    def pct_change_mid(x1, x2):
        return (x2 - x1) / ((x1 + x2) / 2)

    def price_elasticity(p1, q1, p2, q2):
        return pct_change_mid(q1, q2) / pct_change_mid(p1, p2)

    def classify(e):
        a = abs(e)
        if abs(a - 1) <= 1e-9:
            return "unit elastic"
        return "elastic" if a > 1 else "inelastic"

    def revenue_change(p1, q1, p2, q2):
        return p2 * q2 - p1 * q1

    def income_type(inc1, q1, inc2, q2):
        e = pct_change_mid(q1, q2) / pct_change_mid(inc1, inc2)
        if e < 0:
            return "inferior"
        return "luxury" if e > 1 else "necessity"

    def relationship(pb1, qa1, pb2, qa2):
        e = pct_change_mid(qa1, qa2) / pct_change_mid(pb1, pb2)
        if e > 0:
            return "substitutes"
        if e < 0:
            return "complements"
        return "unrelated"

    def predict_revenue(e, price_up):
        kind = classify(e)
        if kind == "unit elastic":
            return "same"
        up = (kind == "inelastic") == price_up
        return "up" if up else "down"
  hint: 'For predict_revenue: inelastic means price and revenue move together; elastic means they move in opposite directions.'
  kind: code
  lang: python
  prompt: |-
    Implement elasticity calculations with the midpoint method.

    1. `pct_change_mid(x1, x2)` → `(x2 - x1) / ((x1 + x2) / 2)`.
    2. `price_elasticity(p1, q1, p2, q2)` → `%ΔQ / %ΔP` (a negative number for normal demand).
    3. `classify(e)` → `"elastic"`, `"inelastic"` or `"unit elastic"` using `abs(e)` (tolerance 1e-9 for unit).
    4. `revenue_change(p1, q1, p2, q2)` → `p2*q2 - p1*q1`.
    5. `income_type(inc1, q1, inc2, q2)` → `"inferior"` if the income elasticity < 0, `"luxury"` if > 1, else `"necessity"`.
    6. `relationship(pb1, qa1, pb2, qa2)` → `"substitutes"` if the cross elasticity > 0, `"complements"` if < 0,
       else `"unrelated"`.
    7. `predict_revenue(e, price_up)` → `"up"`, `"down"` or `"same"`: the direction of revenue when the price
       rises (`price_up=True`) or falls, given the elasticity.
  starter: |-
    def pct_change_mid(x1, x2):
        raise NotImplementedError

    def price_elasticity(p1, q1, p2, q2):
        raise NotImplementedError

    def classify(e):
        raise NotImplementedError

    def revenue_change(p1, q1, p2, q2):
        raise NotImplementedError

    def income_type(inc1, q1, inc2, q2):
        raise NotImplementedError

    def relationship(pb1, qa1, pb2, qa2):
        raise NotImplementedError

    def predict_revenue(e, price_up):
        raise NotImplementedError
  tests:
    - |-
      e = price_elasticity(10, 100, 12, 80)
      assert abs(e - (-20 / 90) / (2 / 11)) < 1e-12 and abs(e + 1.2222) < 1e-4
      assert classify(e) == "elastic" and revenue_change(10, 100, 12, 80) == -40
      assert abs(price_elasticity(12, 80, 10, 100) - e) < 1e-12          # midpoint: same both ways
    - |-
      e = price_elasticity(2.0, 1000, 2.2, 970)                          # fuel: barely moves
      assert classify(e) == "inelastic" and revenue_change(2.0, 1000, 2.2, 970) > 0
      assert classify(-1.0) == "unit elastic"
      assert predict_revenue(-0.3, True) == "up" and predict_revenue(-0.3, False) == "down"
      assert predict_revenue(-2.5, True) == "down" and predict_revenue(-2.5, False) == "up"
      assert predict_revenue(-1.0, True) == "same"
    - |-
      assert income_type(40_000, 10, 44_000, 8) == "inferior"            # instant noodles
      assert income_type(40_000, 10, 44_000, 15) == "luxury"             # restaurant meals
      assert income_type(40_000, 10, 44_000, 10.4) == "necessity"
      assert relationship(3, 100, 4, 120) == "substitutes"               # tea price up → more coffee
      assert relationship(3, 100, 4, 80) == "complements"                # printer ink price up → fewer printers
      assert relationship(3, 100, 4, 100) == "unrelated"
subject: Introduction to Economics
title: Practice - Elasticity and Revenue
---

# Practice: Elasticity and Revenue

> Hands-on companion to *Elasticity of Demand and Supply*.

```text
midpoint %Δx = (x2 − x1) / ((x1 + x2) / 2)
price elasticity of demand = %ΔQ / %ΔP           (negative for normal demand)
income elasticity           = %ΔQ / %ΔIncome      (> 0 normal, < 0 inferior, > 1 luxury)
cross-price elasticity      = %ΔQ_A / %ΔP_B        (> 0 substitutes, < 0 complements)
```

Classify a price elasticity by its **absolute value**: above 1 is elastic,
below 1 inelastic, exactly 1 unit elastic.

### The tax-revenue puzzle

Why do governments tax fuel and cigarettes so heavily? Because demand is
inelastic, so a higher price cuts quantity only a little and revenue rises.
You'll check the **total revenue test** numerically: for inelastic demand,
price up means revenue up; for elastic demand, price up means revenue down.

### Analogy

Elasticity is how "jumpy" buyers are. A jumpy customer walks away at the first
price rise because there is a substitute next door. A captive one, who needs
their medicine and has no alternative, pays the higher price.
