---
created: "2026-12-14"
id: practice-costs-profit-and-market-power
source: meari-course
study:
  answer: |-
    def cost_table(fixed, variable):
        rows = []
        for q, vc in enumerate(variable):
            tc = fixed + vc
            rows.append({"q": q, "tc": tc,
                         "mc": None if q == 0 else vc - variable[q - 1],
                         "atc": None if q == 0 else tc / q})
        return rows

    def best_output(fixed, variable, price):
        best = 0
        for q in range(len(variable)):
            if profit(fixed, variable, price, q) >= profit(fixed, variable, price, best):
                best = q
        return best

    def profit(fixed, variable, price, q):
        return price * q - (fixed + variable[q])

    def produce_or_shutdown(fixed, variable, price):
        q = best_output(fixed, variable, price)
        return "produce" if q > 0 and price * q >= variable[q] else "shutdown"

    def competitive(a, b, c):
        return c, (a - c) / b

    def monopoly(a, b, c):
        q = (a - c) / (2 * b)
        return a - b * q, q

    def welfare(a, b, c, P, Q):
        _, qc = competitive(a, b, c)
        return {"cs": 0.5 * Q * (a - P), "ps": (P - c) * Q, "dwl": 0.5 * (P - c) * (qc - Q)}
  hint: MC at q is variable[q] - variable[q-1]. For monopoly, set MR = a - 2bQ equal to c.
  kind: code
  lang: python
  prompt: |-
    Implement a cost table and compare market structures.

    1. `cost_table(fixed, variable)` → a list of dicts for Q = 0..len(variable)-1, with keys `q`, `tc`, `mc` and `atc`.
       `variable[q]` is the variable cost of producing q, and `variable[0]` is 0. `mc` and `atc` are None at q = 0.
    2. `best_output(fixed, variable, price)` → the q in 0..N with the highest profit (on a tie, the larger q).
    3. `profit(fixed, variable, price, q)` → `price*q - (fixed + variable[q])`.
    4. `produce_or_shutdown(fixed, variable, price)` → `"produce"` if, at `best_output`, revenue ≥ variable cost;
       else `"shutdown"`.
    5. `competitive(a, b, c)` and `monopoly(a, b, c)` → `(P, Q)` for demand `P = a - bQ` and constant MC `c`.
    6. `welfare(a, b, c, P, Q)` → dict with `cs`, `ps` (`(P-c)*Q`) and `dwl` (relative to the competitive outcome).
  starter: |-
    def cost_table(fixed, variable):
        raise NotImplementedError

    def best_output(fixed, variable, price):
        raise NotImplementedError

    def profit(fixed, variable, price, q):
        raise NotImplementedError

    def produce_or_shutdown(fixed, variable, price):
        raise NotImplementedError

    def competitive(a, b, c):
        raise NotImplementedError

    def monopoly(a, b, c):
        raise NotImplementedError

    def welfare(a, b, c, P, Q):
        raise NotImplementedError
  tests:
    - |-
      V = [0, 30, 50, 80, 120, 180]
      t = cost_table(100, V)
      assert [r["tc"] for r in t] == [100, 130, 150, 180, 220, 280]
      assert [r["mc"] for r in t] == [None, 30, 20, 30, 40, 60]
      assert t[4]["atc"] == 55 and t[0]["atc"] is None
    - |-
      V = [0, 30, 50, 80, 120, 180]
      assert best_output(100, V, 45) == 4 and profit(100, V, 45, 4) == -40
      assert produce_or_shutdown(100, V, 45) == "produce"            # a loss of 40 beats a loss of 100
      assert best_output(100, V, 60) == 5 and best_output(100, V, 10) == 0
      assert produce_or_shutdown(100, V, 10) == "shutdown"
      V2 = [0, 60, 80, 130]                                          # an expensive first unit: MC 60, 20, 50
      assert best_output(0, V2, 45) == 2                              # stopping at "MC 60 > 45" would be wrong
      assert produce_or_shutdown(0, V2, 45) == "produce"
      assert best_output(0, V2, 35) == 0 and produce_or_shutdown(0, V2, 35) == "shutdown"
    - |-
      assert competitive(100, 1, 20) == (20, 80)
      assert monopoly(100, 1, 20) == (60, 40)
      w = welfare(100, 1, 20, 60, 40)
      assert w == {"cs": 800.0, "ps": 1600, "dwl": 800.0}
      wc = welfare(100, 1, 20, 20, 80)
      assert wc == {"cs": 3200.0, "ps": 0, "dwl": 0.0}
      P, Q = monopoly(120, 2, 40)
      assert (P, Q) == (80, 20) and welfare(120, 2, 40, P, Q)["dwl"] == 400
subject: Introduction to Economics
title: Practice - Costs, Profit and Market Power
---

# Practice: Costs, Profit and Market Power

> Hands-on companion to *Costs, Production, and Profit* and *Perfect
> Competition and Monopoly*.

### Part 1: a firm's cost table

Given a fixed cost and a list of variable costs for Q = 0, 1, 2, … you'll
compute total, average and marginal cost, then answer the price-taker's two
questions:

1. **How much?** Produce the Q with the highest profit. For the usual cost
   tables, this is where you keep adding units while MC ≤ price. When the
   first units are expensive (MC falls before it rises), stopping at the first
   MC > price would be a mistake, so compare profits directly.
2. **Produce or shut down?** In the short run, produce if revenue ≥ variable
   cost; otherwise shut down and lose only the fixed cost.

### Part 2: monopoly vs competition

Linear demand `P = a − b·Q`, constant marginal cost `c`:

```text
competition:   P = c,              Q = (a − c) / b
monopoly:      MR = a − 2bQ = c  →  Q = (a − c) / (2b),  P = (a + c) / 2
consumer surplus  = ½ × Q × (a − P)
deadweight loss   = ½ × (P_m − c) × (Q_c − Q_m)
```

You'll reproduce the lesson's numbers: a = 100, b = 1, c = 20 gives a monopoly
price of 60, monopoly quantity 40, and a deadweight loss of 800.
