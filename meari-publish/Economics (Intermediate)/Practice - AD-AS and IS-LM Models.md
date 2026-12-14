---
created: "2026-12-14"
id: practice-ad-as-and-is-lm-models
source: meari-course
study:
  answer: |-
    def adas(a, b, c, d):
        P = (a - c) / (b + d)
        return P, a - b * P

    def output_gap(Y, Y_pot):
        return Y / Y_pot - 1

    def classify_shock(P0, Y0, P1, Y1):
        up_p, up_y = P1 > P0, Y1 > Y0
        if up_p and up_y:
            return "demand up"
        if not up_p and not up_y:
            return "demand down"
        return "supply down" if up_p else "supply up"

    def islm(A, m, k, n):
        Y = (A - m * k) / (1 + m * n)
        return Y, k + n * Y

    def crowding_out(A, m, k, n, dA):
        y0, _ = islm(A, m, k, n)
        y1, _ = islm(A + dA, m, k, n)
        return y1 - y0, dA
  hint: 'Substitute the LM curve into IS: Y = A - m(k + nY) → Y(1 + mn) = A - mk.'
  kind: code
  lang: python
  prompt: |-
    Implement small macro models.

    1. `adas(a, b, c, d)` → `(P, Y)`.
    2. `output_gap(Y, Y_pot)` → `Y / Y_pot - 1`.
    3. `classify_shock(P0, Y0, P1, Y1)` → one of `"demand up"`, `"demand down"`, `"supply up"`, `"supply down"`
       (P and Y both up means demand up; P up and Y down means supply down; and so on).
    4. `islm(A, m, k, n)` → `(Y, r)`.
    5. `crowding_out(A, m, k, n, dA)` → `(dY_rate_rises, dY_rate_fixed)`. The first is the change in IS-LM output when
       A rises by dA. The second is `dA`, the full shift with the rate held fixed.
  starter: |-
    def adas(a, b, c, d):
        raise NotImplementedError

    def output_gap(Y, Y_pot):
        raise NotImplementedError

    def classify_shock(P0, Y0, P1, Y1):
        raise NotImplementedError

    def islm(A, m, k, n):
        raise NotImplementedError

    def crowding_out(A, m, k, n, dA):
        raise NotImplementedError
  tests:
    - |-
      assert adas(1200, 20, 400, 20) == (20.0, 800.0)
      P, Y = adas(1200, 20, 300, 20)
      assert (P, Y) == (22.5, 750.0) and abs(output_gap(Y, 800) + 0.0625) < 1e-12
      assert classify_shock(20, 800, P, Y) == "supply down"
    - |-
      P1, Y1 = adas(1300, 20, 400, 20)
      assert classify_shock(20, 800, P1, Y1) == "demand up"
      P2, Y2 = adas(1100, 20, 400, 20)
      assert classify_shock(20, 800, P2, Y2) == "demand down"
      P3, Y3 = adas(1200, 20, 500, 20)
      assert classify_shock(20, 800, P3, Y3) == "supply up"
    - |-
      Y, r = islm(1000, 50, -2, 0.005)
      assert abs(Y - 880) < 1e-9 and abs(r - 2.4) < 1e-9
      d_rise, d_fixed = crowding_out(1000, 50, -2, 0.005, 100)
      assert abs(d_rise - 80) < 1e-9 and d_fixed == 100          # 20 of the 100 crowded out
subject: Economics (Intermediate)
title: Practice - AD-AS and IS-LM Models
---

# Practice: AD-AS and IS-LM Models

> Hands-on companion to *Aggregate Demand and Aggregate Supply* and *Interest
> Rates and the IS-LM Intuition*.

### AD-AS

```text
AD:    Y = a − b·P
SRAS:  Y = c + d·P
LRAS:  Y = Y_potential
equilibrium:  P = (a − c)/(b + d),   Y = a − b·P
output gap = Y / Y_potential − 1
```

You'll write a classifier that, given the old and new equilibria, says which
kind of shock happened: demand or supply, positive or negative.

### IS-LM

```text
IS:  Y = A − m·r          (spending falls as the interest rate rises)
LM:  r = k + n·Y          (money demand pushes rates up as output rises)
solve:  Y = (A − m·k) / (1 + m·n),   r = k + n·Y
```

A fiscal expansion raises `A`. If the central bank lets the rate rise, output
rises **less** than the shift, because of **crowding out**. If it holds `r`
fixed, output rises by the full shift.
