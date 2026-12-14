---
created: "2026-12-14"
id: practice-supply-demand-and-equilibrium
source: meari-course
study:
  answer: |-
    def qd(demand, p):
        a, b = demand
        return max(0.0, a - b * p)

    def qs(supply, p):
        c, d = supply
        return max(0.0, c + d * p)

    def equilibrium(demand, supply):
        (a, b), (c, d) = demand, supply
        p = (a - c) / (b + d)
        return p, a - b * p

    def excess_demand(demand, supply, p):
        return qd(demand, p) - qs(supply, p)

    def situation(demand, supply, p):
        e = excess_demand(demand, supply, p)
        if abs(e) <= 1e-9:
            return "equilibrium"
        return "shortage" if e > 0 else "surplus"

    def shift(curve, delta):
        return (curve[0] + delta, curve[1])

    def adjust_price(demand, supply, p0, k, steps):
        ps = [p0]
        for _ in range(steps):
            ps.append(ps[-1] + k * excess_demand(demand, supply, ps[-1]))
        return ps

    def _dir(new, old):
        if abs(new - old) <= 1e-9:
            return "same"
        return "up" if new > old else "down"

    def comparative_statics(demand, supply, new_demand, new_supply):
        p0, q0 = equilibrium(demand, supply)
        p1, q1 = equilibrium(new_demand, new_supply)
        return _dir(p1, p0), _dir(q1, q0)
  hint: Equilibrium P* = (a - c) / (b + d). For comparative statics, solve both equilibria and compare.
  kind: code
  lang: python
  prompt: |-
    Implement linear supply and demand. Demand is `(a, b)` meaning `Qd = a - b*P`, and supply is `(c, d)` meaning `Qs = c + d*P`.

    1. `qd(demand, p)` and `qs(supply, p)`, each clamped at 0 (no negative quantities).
    2. `equilibrium(demand, supply)` → `(P*, Q*)` from the formula. Assume Q* is positive.
    3. `excess_demand(demand, supply, p)` → `qd - qs` (positive means a shortage).
    4. `situation(demand, supply, p)` → `"shortage"`, `"surplus"` or `"equilibrium"` (within 1e-9).
    5. `shift(curve, delta)` → a new curve with its intercept moved by `delta` (positive means more at every price).
    6. `adjust_price(demand, supply, p0, k, steps)` → the list of prices `[p0, p1, ..., p_steps]` using
       `p_next = p + k * excess_demand(p)`.
    7. `comparative_statics(demand, supply, new_demand, new_supply)` → `(price_direction, quantity_direction)`,
       each one of `"up"`, `"down"` or `"same"` (with a 1e-9 tolerance).
  starter: |-
    def qd(demand, p):
        raise NotImplementedError

    def qs(supply, p):
        raise NotImplementedError

    def equilibrium(demand, supply):
        raise NotImplementedError

    def excess_demand(demand, supply, p):
        raise NotImplementedError

    def situation(demand, supply, p):
        raise NotImplementedError

    def shift(curve, delta):
        raise NotImplementedError

    def adjust_price(demand, supply, p0, k, steps):
        raise NotImplementedError

    def comparative_statics(demand, supply, new_demand, new_supply):
        raise NotImplementedError
  tests:
    - |-
      D, S = (100, 2), (-20, 3)
      assert qd(D, 10) == 80 and qs(S, 10) == 10 and qs(S, 5) == 0.0 and qd(D, 60) == 0.0
      assert equilibrium(D, S) == (24.0, 52.0)
      assert excess_demand(D, S, 20) == 20 and situation(D, S, 20) == "shortage"
      assert situation(D, S, 30) == "surplus" and situation(D, S, 24) == "equilibrium"
    - |-
      D, S = (100, 2), (-20, 3)
      assert shift(D, 20) == (120, 2) and equilibrium(shift(D, 20), S) == (28.0, 64.0)
      assert comparative_statics(D, S, shift(D, 20), S) == ("up", "up")
      assert comparative_statics(D, S, D, shift(S, 25)) == ("down", "up")
      assert comparative_statics(D, S, D, shift(S, -15)) == ("up", "down")
      assert comparative_statics(D, S, shift(D, 10), shift(S, 10)) == ("same", "up")
    - |-
      D, S = (100, 2), (-20, 3)
      ps = adjust_price(D, S, 5.0, 0.05, 200)
      assert len(ps) == 201 and abs(ps[-1] - 24) < 1e-6                 # converges to P*
      osc = adjust_price(D, S, 23.0, 0.3, 30)
      assert osc[1] > 24 > osc[2] and abs(osc[-1] - 24) < 1e-6           # k = 0.3: overshoots, but settles
      wild = adjust_price(D, S, 23.0, 0.45, 10)
      assert abs(wild[-1] - 24) > 5                                       # k = 0.45: each swing is bigger
subject: Introduction to Economics
title: Practice - Supply, Demand and Equilibrium
---

# Practice: Supply, Demand and Equilibrium

> Hands-on companion to *Demand*, *Supply* and *Market Equilibrium*.

We'll use **linear** curves, stored as a pair of numbers:

```text
demand:  Qd = a − b·P      stored as (a, b)
supply:  Qs = c + d·P      stored as (c, d)
equilibrium:  a − bP = c + dP   →   P* = (a − c) / (b + d)
```

Away from equilibrium, `Qd − Qs` is **excess demand** (a shortage, if
positive) or **excess supply** (a surplus, if negative).

### How a market "finds" the price

Real markets don't solve equations. Prices drift up when buyers can't find
goods and down when goods sit unsold. You'll simulate that:

```text
P_next = P + k × (Qd(P) − Qs(P))
```

With a small enough `k` this converges to `P*`, just as Adam Smith's "invisible
hand" suggests. With a larger `k` the price overshoots and swings back and
forth around `P*`. If `k` is too large, each swing is bigger than the last.
Here excess demand changes by `−(b + d)` per \$1, so the gap to `P*` is
multiplied by `1 − k(b + d)` each step. It converges only if that factor lies
between −1 and 1.

### Analogy

Think of a thermostat for prices: too many shoppers and the price warms up,
too much stock left over and it cools down, until it settles where
nobody is left wanting.
