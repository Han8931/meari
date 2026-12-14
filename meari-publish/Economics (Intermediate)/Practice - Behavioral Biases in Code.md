---
created: "2026-12-14"
id: practice-behavioral-biases-in-code
source: meari-course
study:
  answer: |-
    def value(x, alpha=0.88, lam=2.25):
        return x ** alpha if x >= 0 else -lam * (-x) ** alpha

    def expected_value(gamble):
        return sum(p * x for p, x in gamble)

    def prospect_value(gamble, alpha=0.88, lam=2.25):
        return sum(p * value(x, alpha, lam) for p, x in gamble)

    def accepts(gamble, **kw):
        return prospect_value(gamble, **kw) >= 0

    def pv(x, t, beta, delta):
        return x if t == 0 else beta * delta ** t * x

    def chooses_later(x_soon, t_soon, x_late, t_late, beta, delta):
        return pv(x_late, t_late, beta, delta) > pv(x_soon, t_soon, beta, delta)

    def reverses(x_soon, x_late, gap, far, beta, delta):
        near = chooses_later(x_soon, 0, x_late, gap, beta, delta)
        later = chooses_later(x_soon, far, x_late, far + gap, beta, delta)
        return (not near) and later

    def tempted_to_sell(positions):
        return sorted(n for n, (b, now) in positions.items() if now > b)
  hint: pv is x at t = 0 and beta * delta**t * x after that. A reversal means 'soon' wins when near, but 'late' wins when both are far.
  kind: code
  lang: python
  prompt: |-
    Implement behavioral-economics tools.

    1. `value(x, alpha=0.88, lam=2.25)` → the prospect-theory value.
    2. `expected_value(gamble)` and `prospect_value(gamble, alpha=0.88, lam=2.25)`, where a gamble is a list of
       `(p, x)`.
    3. `accepts(gamble, **kw)` → `prospect_value >= 0`.
    4. `pv(x, t, beta, delta)` → present value under β-δ discounting.
    5. `chooses_later(x_soon, t_soon, x_late, t_late, beta, delta)` → True if `pv` of the later option is greater.
    6. `reverses(x_soon, x_late, gap, far, beta, delta)` → True if the person picks soon at (0, gap) but late at
       (far, far+gap).
    7. `tempted_to_sell(positions)` → the sorted names of positions with current price > purchase price.
       `positions` maps name → `(bought, now)`.
  starter: |-
    def value(x, alpha=0.88, lam=2.25):
        raise NotImplementedError

    def expected_value(gamble):
        raise NotImplementedError

    def prospect_value(gamble, alpha=0.88, lam=2.25):
        raise NotImplementedError

    def accepts(gamble, **kw):
        raise NotImplementedError

    def pv(x, t, beta, delta):
        raise NotImplementedError

    def chooses_later(x_soon, t_soon, x_late, t_late, beta, delta):
        raise NotImplementedError

    def reverses(x_soon, x_late, gap, far, beta, delta):
        raise NotImplementedError

    def tempted_to_sell(positions):
        raise NotImplementedError
  tests:
    - |-
      coin = [(0.5, 150), (0.5, -100)]
      assert expected_value(coin) == 25
      assert accepts(coin) is False                                   # positive EV, still refused
      assert accepts(coin, alpha=1.0, lam=2.0) is False and abs(prospect_value(coin, alpha=1.0, lam=2.0) + 25) < 1e-12
      assert accepts([(0.5, 300), (0.5, -100)], alpha=1.0, lam=2.0) is True
      assert value(0) == 0 and value(-10, 1.0, 2.0) == -20
    - |-
      assert chooses_later(100, 0, 110, 1, 0.7, 0.999) is False       # now beats tomorrow
      assert chooses_later(100, 30, 110, 31, 0.7, 0.999) is True      # but waiting a day later is fine
      assert reverses(100, 110, 1, 30, 0.7, 0.999) is True
      assert reverses(100, 110, 1, 30, 1.0, 0.95) is False             # exponential: consistent
    - |-
      p = {"A": (100, 130), "B": (50, 40), "C": (20, 20), "D": (10, 12)}
      assert tempted_to_sell(p) == ["A", "D"]
subject: Economics (Intermediate)
title: Practice - Behavioral Biases in Code
---

# Practice: Behavioral Biases in Code

> Hands-on companion to *Behavioral Economics and Market Anomalies*.

### Prospect theory's value function

```text
v(x) = x^α               for gains  (x ≥ 0)
v(x) = −λ·(−x)^α         for losses
```

Typical estimates are α ≈ 0.88 and λ ≈ 2.25. A gamble is a list of
`(probability, outcome)`. People (roughly) accept it if `Σ p·v(x) ≥ 0`, even
when its expected value says otherwise.

### Present bias (β-δ discounting)

The value today of an amount `x` received after `t` days:

```text
t = 0:  x
t > 0:  β · δ^t · x
```

With β < 1 a person can prefer "\$100 now over \$110 tomorrow" but also
"\$110 in 31 days over \$100 in 30 days": a **preference reversal**. An
exponential discounter (β = 1) never reverses.

### The disposition effect

Investors tend to sell winners too early and hold losers too long. Given a
portfolio's purchase prices and current prices, you'll identify which
positions a loss-averse investor is tempted to sell (the gains).
