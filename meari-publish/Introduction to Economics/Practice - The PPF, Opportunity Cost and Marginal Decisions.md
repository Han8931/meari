---
created: "2026-12-14"
id: practice-the-ppf-opportunity-cost-and-marginal-decisions
source: meari-course
study:
  answer: |-
    def opportunity_costs(ppf):
        return [(y0 - y1) / (x1 - x0) for (x0, y0), (x1, y1) in zip(ppf, ppf[1:])]

    def increasing_cost(ppf):
        oc = opportunity_costs(ppf)
        return all(b > a for a, b in zip(oc, oc[1:]))

    def frontier_y(ppf, x):
        if x < ppf[0][0] or x > ppf[-1][0]:
            raise ValueError("x outside the frontier")
        for (x0, y0), (x1, y1) in zip(ppf, ppf[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)

    def classify(ppf, x, y):
        if x < ppf[0][0] or x > ppf[-1][0]:
            return "unattainable"
        fy = frontier_y(ppf, x)
        if abs(y - fy) <= 1e-9:
            return "efficient"
        return "inefficient" if y < fy else "unattainable"

    def units_to_buy(marginal_benefits, price):
        n = 0
        for mb in marginal_benefits:
            if mb < price:
                break
            n += 1
        return n

    def net_benefit(marginal_benefits, price, n):
        return sum(mb - price for mb in marginal_benefits[:n])

    def should_go(future_benefit, future_cost, sunk_cost):
        return future_benefit > future_cost
  hint: Opportunity cost per segment = (y0 - y1) / (x1 - x0). For classify, compare y with the interpolated frontier y.
  kind: code
  lang: python
  prompt: |-
    Implement PPF and marginal-decision helpers. A frontier is a list of `(x, y)` points with x increasing and y decreasing.

    1. `opportunity_costs(ppf)` → a list of y given up per unit of x for each segment.
    2. `increasing_cost(ppf)` → True if each segment's opportunity cost is strictly greater than the previous one.
    3. `frontier_y(ppf, x)` → the frontier's y at `x`, by linear interpolation. Raise `ValueError` if x is outside the range.
    4. `classify(ppf, x, y)` → `"efficient"` (within 1e-9 of the frontier), `"inefficient"` (below it) or
       `"unattainable"` (above it, or x beyond the frontier's range).
    5. `units_to_buy(marginal_benefits, price)` → how many units to buy, adding units in order while MB ≥ price.
       Stop at the first unit whose MB < price.
    6. `net_benefit(marginal_benefits, price, n)` → total net benefit of buying the first `n` units.
    7. `should_go(future_benefit, future_cost, sunk_cost)` → True if going is better. Sunk cost must not matter.
  starter: |-
    def opportunity_costs(ppf):
        raise NotImplementedError

    def increasing_cost(ppf):
        raise NotImplementedError

    def frontier_y(ppf, x):
        raise NotImplementedError

    def classify(ppf, x, y):
        raise NotImplementedError

    def units_to_buy(marginal_benefits, price):
        raise NotImplementedError

    def net_benefit(marginal_benefits, price, n):
        raise NotImplementedError

    def should_go(future_benefit, future_cost, sunk_cost):
        raise NotImplementedError
  tests:
    - |-
      ppf = [(0, 100), (20, 90), (40, 60), (50, 0)]
      assert opportunity_costs(ppf) == [0.5, 1.5, 6.0]
      assert increasing_cost(ppf) is True
      assert increasing_cost([(0, 10), (5, 5), (10, 0)]) is False          # straight line: constant cost
    - |-
      ppf = [(0, 100), (20, 90), (40, 60), (50, 0)]
      assert frontier_y(ppf, 30) == 75.0 and frontier_y(ppf, 0) == 100
      assert classify(ppf, 30, 75) == "efficient"
      assert classify(ppf, 30, 50) == "inefficient"
      assert classify(ppf, 30, 80) == "unattainable" and classify(ppf, 60, 0) == "unattainable"
      try:
          frontier_y(ppf, -1)
      except ValueError:
          pass
      else:
          raise AssertionError("x outside the frontier must raise")
    - |-
      mb = [10, 7, 4, 2]
      assert units_to_buy(mb, 5) == 2 and net_benefit(mb, 5, 2) == 7
      assert net_benefit(mb, 5, 3) == 6                              # the third slice makes you worse off
      assert units_to_buy([10, 3, 9], 5) == 1                        # stop at the first MB < price
      assert units_to_buy(mb, 1) == 4 and units_to_buy(mb, 11) == 0
    - |-
      assert should_go(50, 20, 0) is True
      assert should_go(50, 20, 1000) is True                          # sunk cost changes nothing
      assert should_go(10, 30, 80) is False                           # feeling ill: stay home, even though you paid $80
subject: Introduction to Economics
title: Practice - The PPF, Opportunity Cost and Marginal Decisions
---

# Practice: The PPF, Opportunity Cost and Marginal Decisions

> Hands-on companion to *Scarcity*, *Opportunity Cost and Trade-offs* and
> *Marginal Thinking and Incentives*.

A production possibilities frontier can be stored as a list of points
`(x, y)` with x increasing and y decreasing, such as cars and wheat:

```text
[(0, 100), (20, 90), (40, 60), (50, 0)]
```

Between two points, the **opportunity cost of one more x** is
`(y_before − y_after) / (x_after − x_before)`: how much y you give up per unit
of x. If these costs keep rising, the frontier **bows outward**, which is the
law of increasing opportunity cost.

To test whether a combination is attainable, connect the points with straight
lines and compare. A point **on** the line is efficient, one **below** it is
inefficient (idle resources), and one **above** it is unattainable for now.

Two decision rules:

* **Marginal:** keep adding units while marginal benefit ≥ marginal cost.
* **Ignore sunk costs:** compare only the future benefit and future cost of
  each option. Money already spent and unrecoverable appears in every option
  equally, so it cannot change the answer.

### Analogy

A PPF is a menu with a fixed budget. The opportunity cost is what you cross off
to add a dish. Marginal thinking is deciding whether to order one more dish.
A sunk cost is the bill for the starter you already ate: it should not affect
whether you order dessert.
