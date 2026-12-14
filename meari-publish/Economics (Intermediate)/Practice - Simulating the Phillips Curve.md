---
created: "2026-12-14"
id: practice-simulating-the-phillips-curve
source: meari-course
study:
  answer: |-
    def inflation(expected, u, u_n, beta):
        return expected - beta * (u - u_n)

    def simulate(unemployment, u_n, beta, pi0, mode, target=2.0, w=0.5):
        out, last = [], pi0
        for u in unemployment:
            if mode == "adaptive":
                exp = last
            elif mode == "anchored":
                exp = target
            elif mode == "partial":
                exp = w * target + (1 - w) * last
            else:
                raise ValueError(mode)
            last = inflation(exp, u, u_n, beta)
            out.append(last)
        return out

    def sacrifice_ratio(unemployment, u_n, inflations, pi0):
        return sum(u - u_n for u in unemployment) / (pi0 - inflations[-1])
  hint: Keep track of last year's actual inflation; expected inflation depends on the mode.
  kind: code
  lang: python
  prompt: |-
    Simulate the expectations-augmented Phillips curve.

    1. `inflation(expected, u, u_n, beta)` → `expected - beta*(u - u_n)`.
    2. `simulate(unemployment, u_n, beta, pi0, mode, target=2.0, w=0.5)` → a list of inflation rates, one per entry of
       `unemployment`. `pi0` is last year's inflation. Expected inflation each year depends on `mode`:
       `"adaptive"` uses last year's actual inflation, `"anchored"` uses `target`, and `"partial"` uses
       `w*target + (1-w)*last`.
    3. `sacrifice_ratio(unemployment, u_n, inflations, pi0)` → the sum of `(u - u_n)` over the years divided by the
       total fall in inflation (`pi0 - inflations[-1]`).
  starter: |-
    def inflation(expected, u, u_n, beta):
        raise NotImplementedError

    def simulate(unemployment, u_n, beta, pi0, mode, target=2.0, w=0.5):
        raise NotImplementedError

    def sacrifice_ratio(unemployment, u_n, inflations, pi0):
        raise NotImplementedError
  tests:
    - |-
      assert inflation(2.0, 3.5, 4.5, 0.5) == 2.5
      a = simulate([3.5] * 3, 4.5, 0.5, 2.0, "adaptive")
      assert a == [2.5, 3.0, 3.5]
      an = simulate([3.5] * 10, 4.5, 0.5, 2.0, "anchored")
      assert all(x == 2.5 for x in an)                           # anchored: no acceleration
    - |-
      p = simulate([3.5] * 40, 4.5, 0.5, 2.0, "partial")
      assert all(b >= a for a, b in zip(p, p[1:])) and abs(p[-1] - 3.0) < 1e-6   # levels off at 3%
      assert simulate([4.5] * 5, 4.5, 0.5, 3.0, "adaptive") == [3.0] * 5         # at u_n inflation just persists
    - |-
      u = [6.5, 6.5]                                             # 2 points above u_n for 2 years
      infl = simulate(u, 4.5, 0.5, 6.0, "adaptive")
      assert infl == [5.0, 4.0]
      assert sacrifice_ratio(u, 4.5, infl, 6.0) == 2.0           # 4 point-years buy 2 points of disinflation
subject: Economics (Intermediate)
title: Practice - Simulating the Phillips Curve
---

# Practice: Simulating the Phillips Curve

> Hands-on companion to *The Phillips Curve and Inflation Expectations*.

```text
π_t = π^e_t − β·(u_t − u_n)
```

How people form `π^e` decides everything:

| Expectations | Rule | Holding u below u_n gives… |
|---|---|---|
| **adaptive** | π^e_t = π_{t−1} | inflation rising every year |
| **anchored** | π^e_t = target | a stable, slightly higher inflation |
| **partly anchored** | π^e_t = w·target + (1−w)·π_{t−1} | inflation rising, but levelling off |

You'll simulate all three and compute the **sacrifice ratio**: the extra
unemployment (in point-years) needed to bring inflation down by one point.

### Analogy

Adaptive expectations are a driver who sets their speed by the last mile
travelled: if you push the accelerator, the speed keeps climbing. Anchored
expectations are cruise control: pushes have only a temporary effect.
