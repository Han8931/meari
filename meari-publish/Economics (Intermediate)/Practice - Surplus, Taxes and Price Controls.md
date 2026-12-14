---
created: "2026-12-14"
id: practice-surplus-taxes-and-price-controls
source: meari-course
study:
  answer: |-
    def equilibrium(a, b, c, d):
        q = (a - c) / (b + d)
        return q, a - b * q

    def surplus(a, b, c, d):
        q, p = equilibrium(a, b, c, d)
        return 0.5 * q * (a - p), 0.5 * q * (p - c)

    def tax_outcome(a, b, c, d, t):
        q0, p0 = equilibrium(a, b, c, d)
        q = (a - c - t) / (b + d)
        pb = a - b * q
        return {"q": q, "buyer_price": pb, "seller_price": pb - t, "revenue": t * q,
                "dwl": 0.5 * t * (q0 - q), "buyer_share": (pb - p0) / t}

    def ceiling_outcome(a, b, c, d, cap):
        q0, p0 = equilibrium(a, b, c, d)
        if cap >= p0:
            return {"q": q0, "shortage": 0.0, "dwl": 0.0}
        qs = (cap - c) / d
        qd = (a - cap) / b
        gap = (a - b * qs) - (c + d * qs)
        return {"q": qs, "shortage": qd - qs, "dwl": 0.5 * gap * (q0 - qs)}

    def dwl_ratio(a, b, c, d, t):
        return tax_outcome(a, b, c, d, 2 * t)["dwl"] / tax_outcome(a, b, c, d, t)["dwl"]
  hint: 'With a tax: a - bQ = c + dQ + t. Buyers'' share of the burden = (P_buyer - P*) / t.'
  kind: code
  lang: python
  prompt: |-
    Use inverse linear demand `P = a - b*Q` and supply `P = c + d*Q`.

    1. `equilibrium(a, b, c, d)` → `(Q*, P*)`.
    2. `surplus(a, b, c, d)` → `(cs, ps)` at equilibrium.
    3. `tax_outcome(a, b, c, d, t)` → dict with `q`, `buyer_price`, `seller_price`, `revenue`, `dwl` and `buyer_share`.
    4. `ceiling_outcome(a, b, c, d, cap)` → dict with `q`, `shortage` and `dwl`. If `cap >= P*` the ceiling doesn't bind:
       return the equilibrium q, a shortage of 0 and a dwl of 0. Otherwise use the quantity supplied at the cap.
    5. `dwl_ratio(a, b, c, d, t)` → `dwl(2t) / dwl(t)`. It should be 4 for linear curves.
  starter: |-
    def equilibrium(a, b, c, d):
        raise NotImplementedError

    def surplus(a, b, c, d):
        raise NotImplementedError

    def tax_outcome(a, b, c, d, t):
        raise NotImplementedError

    def ceiling_outcome(a, b, c, d, cap):
        raise NotImplementedError

    def dwl_ratio(a, b, c, d, t):
        raise NotImplementedError
  tests:
    - |-
      assert equilibrium(100, 1, 20, 1) == (40.0, 60.0)
      assert surplus(100, 1, 20, 1) == (800.0, 800.0)
      r = tax_outcome(100, 1, 20, 1, 10)
      assert r == {"q": 35.0, "buyer_price": 65.0, "seller_price": 55.0, "revenue": 350.0, "dwl": 25.0, "buyer_share": 0.5}
    - |-
      r = tax_outcome(100, 3, 20, 1, 8)                       # steep (inelastic) demand
      assert abs(r["buyer_share"] - 0.75) < 1e-12             # b / (b + d): buyers bear 3/4
      r2 = tax_outcome(100, 1, 20, 3, 8)                       # steep supply: sellers bear more
      assert abs(r2["buyer_share"] - 0.25) < 1e-12
      assert abs(dwl_ratio(100, 1, 20, 1, 5) - 4) < 1e-12
    - |-
      c = ceiling_outcome(100, 1, 20, 1, 50)
      assert c == {"q": 30.0, "shortage": 20.0, "dwl": 100.0}
      assert ceiling_outcome(100, 1, 20, 1, 70) == {"q": 40.0, "shortage": 0.0, "dwl": 0.0}
subject: Economics (Intermediate)
title: Practice - Surplus, Taxes and Price Controls
---

# Practice: Surplus, Taxes and Price Controls

> Hands-on companion to *Consumer and Producer Surplus* and *Price Controls,
> Taxes, and Deadweight Loss*.

Inverse linear curves:

```text
demand:  P = a − b·Q          supply:  P = c + d·Q
equilibrium:  Q* = (a − c) / (b + d)
CS = ½·Q·(a − P_buyer)        PS = ½·Q·(P_seller − c)
```

### A per-unit tax `t`

```text
a − bQ = c + dQ + t   →   Q_t = (a − c − t) / (b + d)
buyers pay  P_b = a − b·Q_t     sellers keep  P_s = P_b − t
revenue = t·Q_t                 DWL = ½·t·(Q* − Q_t)
buyers' share of the burden = (P_b − P*) / t = b / (b + d)
```

The **steeper** (more inelastic) side bears more of the tax, whoever legally
pays it.

### A binding price ceiling `p̄ < P*`

Quantity traded is what sellers supply at p̄. The shortage is demand minus
supply at p̄. The DWL is the triangle between the curves from the traded
quantity to Q*.

### Analogy

The tax is a wedge hammered between buyers and sellers. The harder side (the
one that can't easily walk away) gets squeezed more.
