---
created: "2026-12-14"
id: practice-labor-demand-and-monopsony
source: meari-course
study:
  answer: |-
    def mrp(marginal_products, price):
        return [mp * price for mp in marginal_products]

    def workers_hired(marginal_products, price, wage):
        n = 0
        for v in mrp(marginal_products, price):
            if v < wage:
                break
            n += 1
        return n

    def competitive_labor(g, h, e, f):
        L = (g - e) / (h + f)
        return L, e + f * L

    def monopsony(g, h, e, f):
        L = (g - e) / (h + 2 * f)
        return L, e + f * L

    def with_min_wage(g, h, e, f, wmin):
        return min((wmin - e) / f, (g - wmin) / h), wmin
  hint: Monopsony uses the marginal cost of labour e + 2fL instead of the supply curve e + fL.
  kind: code
  lang: python
  prompt: |-
    Implement labour-demand and monopsony calculations.

    1. `mrp(marginal_products, price)` → a list of MRPs.
    2. `workers_hired(marginal_products, price, wage)` → hire in order while MRP ≥ wage. Stop at the first that fails.
    3. `competitive_labor(g, h, e, f)` → `(L, w)` for MRP `g - hL` and supply `w = e + fL`.
    4. `monopsony(g, h, e, f)` → `(L, w)`.
    5. `with_min_wage(g, h, e, f, wmin)` → `(L, wmin)` hired by the monopsonist under a binding minimum wage:
       `L = min((wmin - e)/f, (g - wmin)/h)`.
  starter: |-
    def mrp(marginal_products, price):
        raise NotImplementedError

    def workers_hired(marginal_products, price, wage):
        raise NotImplementedError

    def competitive_labor(g, h, e, f):
        raise NotImplementedError

    def monopsony(g, h, e, f):
        raise NotImplementedError

    def with_min_wage(g, h, e, f, wmin):
        raise NotImplementedError
  tests:
    - |-
      assert mrp([10, 8, 6, 4], 15) == [150, 120, 90, 60]
      assert workers_hired([10, 8, 6, 4], 15, 100) == 2 and workers_hired([10, 8, 6, 4], 15, 80) == 3
      assert workers_hired([10, 8, 6, 4], 15, 200) == 0
    - |-
      Lc, wc = competitive_labor(100, 1, 20, 1)
      Lm, wm = monopsony(100, 1, 20, 1)
      assert (Lc, wc) == (40.0, 60.0)
      assert abs(Lm - 80 / 3) < 1e-12 and abs(wm - (20 + 80 / 3)) < 1e-12
      assert Lm < Lc and wm < wc                                # fewer jobs AND lower pay
    - |-
      Lm, wm = monopsony(100, 1, 20, 1)
      L, w = with_min_wage(100, 1, 20, 1, 55)
      assert wm < 55 < 60 and L == 35 and L > Lm                # a minimum wage raises employment here
      L2, _ = with_min_wage(100, 1, 20, 1, 60)
      assert L2 == 40.0                                         # set at the competitive wage: the competitive outcome
subject: Economics (Intermediate)
title: Practice - Labor Demand and Monopsony
---

# Practice: Labor Demand and Monopsony

> Hands-on companion to *Labor Markets and Wage Determination*.

### Competitive hiring

A firm selling at price `P` hires workers while each one's **marginal revenue
product** is at least the wage:

```text
MRP_n = MP_n × P
```

### Monopsony

A single employer faces an upward-sloping labour supply curve `w(L) = e + f·L`.
To hire one more worker it must raise everyone's wage, so its **marginal
cost of labour** is:

```text
MCL = d(w·L)/dL = e + 2f·L
```

With a linear MRP curve `MRP(L) = g − h·L`:

```text
competitive:  g − hL = e + fL        →  L_c = (g − e) / (h + f),  w_c = e + f·L_c
monopsony:    g − hL = e + 2fL       →  L_m = (g − e) / (h + 2f), w_m = e + f·L_m
```

### The minimum-wage twist

A minimum wage `w̄` between `w_m` and `w_c` makes the labour cost flat at `w̄`
up to the supply curve. The monopsonist then hires `min((w̄ − e)/f,
(g − w̄)/h)`, which is **more** than `L_m`. You'll verify that claim.

### Analogy

The only big employer in a small town is like the only buyer at an auction.
It can pay less by buying less, and a floor on the price can actually
increase how much it buys.
