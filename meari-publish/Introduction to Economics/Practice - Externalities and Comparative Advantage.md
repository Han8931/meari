---
created: "2026-12-14"
id: practice-externalities-and-comparative-advantage
source: meari-course
study:
  answer: |-
    def market_q(a, b, c):
        return (a - c) / b

    def optimal_q(a, b, c, e):
        return (a - c - e) / b

    def externality_dwl(a, b, c, e):
        return 0.5 * abs(e) * abs(market_q(a, b, c) - optimal_q(a, b, c, e))

    def pigouvian(e):
        if e > 0:
            return ("tax", e)
        if e < 0:
            return ("subsidy", -e)
        return ("none", 0)

    def opportunity_cost(out1, out2):
        return out2 / out1

    def specialize(country_a, country_b):
        if opportunity_cost(*country_a) < opportunity_cost(*country_b):
            return 1, 2
        return 2, 1

    def mutually_beneficial(price, country_a, country_b):
        lo, hi = sorted([opportunity_cost(*country_a), opportunity_cost(*country_b)])
        return lo < price < hi

    def gains_from_trade(country_a, country_b, hours):
        h = hours / 2
        before = (h * (country_a[0] + country_b[0]), h * (country_a[1] + country_b[1]))
        ga, gb = specialize(country_a, country_b)
        g1 = (hours * country_a[0] if ga == 1 else 0) + (hours * country_b[0] if gb == 1 else 0)
        g2 = (hours * country_a[1] if ga == 2 else 0) + (hours * country_b[1] if gb == 2 else 0)
        return before, (g1, g2)
  hint: Opportunity cost of good 1 = out2 / out1. Lower opportunity cost of good 1 means specialize in good 1.
  kind: code
  lang: python
  prompt: |-
    Implement externality and trade calculations.

    1. `market_q(a, b, c)` and `optimal_q(a, b, c, e)` for demand `P = a - bQ`, constant MC `c`, external cost `e`
       (a negative `e` is an external benefit).
    2. `externality_dwl(a, b, c, e)` → `0.5 * abs(e) * abs(market_q - optimal_q)`.
    3. `pigouvian(e)` → `("tax", e)` if `e > 0`, `("subsidy", -e)` if `e < 0`, else `("none", 0)`.
    4. `opportunity_cost(out1, out2)` → units of good 2 given up per unit of good 1.
    5. `specialize(country_a, country_b)` — each is `(out1, out2)` per hour. Return `(good_for_a, good_for_b)`,
       each 1 or 2, by comparative advantage in good 1 (the lower opportunity cost of good 1 makes good 1).
       Assume the costs differ.
    6. `mutually_beneficial(price, country_a, country_b)` → True if `price` (good 2 per good 1) lies strictly
       between the two opportunity costs of good 1.
    7. `gains_from_trade(country_a, country_b, hours)` → `(before, after)`, each a tuple `(total_good1, total_good2)`.
       "before" has each country splitting `hours` evenly between the goods. "after" has each country spend all
       its hours on its comparative-advantage good.
  starter: |-
    def market_q(a, b, c):
        raise NotImplementedError

    def optimal_q(a, b, c, e):
        raise NotImplementedError

    def externality_dwl(a, b, c, e):
        raise NotImplementedError

    def pigouvian(e):
        raise NotImplementedError

    def opportunity_cost(out1, out2):
        raise NotImplementedError

    def specialize(country_a, country_b):
        raise NotImplementedError

    def mutually_beneficial(price, country_a, country_b):
        raise NotImplementedError

    def gains_from_trade(country_a, country_b, hours):
        raise NotImplementedError
  tests:
    - |-
      assert market_q(100, 1, 20) == 80 and optimal_q(100, 1, 20, 20) == 60
      assert externality_dwl(100, 1, 20, 20) == 200
      assert pigouvian(20) == ("tax", 20) and pigouvian(-15) == ("subsidy", 15) and pigouvian(0) == ("none", 0)
      assert optimal_q(100, 1, 20, -10) == 90                            # positive externality: market makes too little
    - |-
      A, B = (6, 3), (1, 2)                                              # (chips, shirts) per hour
      assert opportunity_cost(*A) == 0.5 and opportunity_cost(*B) == 2.0   # shirts given up per chip
      assert specialize(A, B) == (1, 2)                                   # A: chips, B: shirts
      assert mutually_beneficial(1.0, A, B) and not mutually_beneficial(3.0, A, B)
      assert not mutually_beneficial(0.5, A, B)                          # at the boundary nobody gains
      assert specialize(B, A) == (2, 1)
    - |-
      A, B = (6, 3), (1, 2)
      before, after = gains_from_trade(A, B, 10)
      assert before == (35.0, 25.0) and after == (60, 20)
      B2 = (1, 4)
      before, after = gains_from_trade(A, B2, 10)
      assert after[0] > before[0] and after[1] > before[1]               # here specializing yields more of BOTH goods
subject: Introduction to Economics
title: Practice - Externalities and Comparative Advantage
---

# Practice: Externalities and Comparative Advantage

> Hands-on companion to *Market Failures and Externalities* and *Comparative
> Advantage and International Trade*.

### Part 1: pricing pollution

Demand `P = a − b·Q`, private marginal cost `c` (constant), and an external
cost `e` per unit:

```text
market:     a − bQ = c        →  Q_m = (a − c) / b
optimal:    a − bQ = c + e    →  Q_o = (a − c − e) / b
deadweight loss of over-production = ½ × e × (Q_m − Q_o)
Pigouvian tax = e
```

For a **positive** externality (say a benefit `e` per vaccination), the market
under-produces, and a subsidy of `e` fixes it. You'll handle both with a signed
`e`.

### Part 2: who should make what?

Given output per hour for two countries and two goods, the opportunity cost of
good 1 is `out2 / out1` units of good 2. The country with the **lower**
opportunity cost of a good should specialize in it. A trade price (in good 2
per unit of good 1) benefits **both** sides only if it lies strictly between
the two countries' opportunity costs.

You'll also compute the **gains from trade**: total output when each country
specializes, compared with each splitting its hours evenly.
