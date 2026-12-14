---
created: "2026-12-14"
id: practice-leverage-margin-calls-and-a-bubble
source: meari-course
study:
  answer: |-
    import statistics

    def levered_return(asset_return, leverage, borrow_rate=0.0):
        r = leverage * asset_return - (leverage - 1) * borrow_rate
        return max(-1.0, r)

    def margin_call_price(loan_per_share, maintenance):
        return loan_per_share / (1 - maintenance)

    def sharpe(returns, risk_free=0.0):
        return (statistics.mean(returns) - risk_free) / statistics.pstdev(returns)

    def simulate_price(V, P0, P1, kappa, phi, steps):
        ps = [P0, P1]
        for _ in range(steps):
            p, prev = ps[-1], ps[-2]
            ps.append(p + kappa * (V - p) + phi * (p - prev))
        return ps

    def max_overshoot(prices, V):
        return max(abs(p - V) for p in prices[2:]) / V
  hint: 'Each new price uses the last two: p + kappa*(V - p) + phi*(p - prev).'
  kind: code
  lang: python
  prompt: |-
    Implement leverage and bubble helpers.

    1. `levered_return(asset_return, leverage, borrow_rate=0.0)` → equity return, floored at -1.0.
    2. `margin_call_price(loan_per_share, maintenance)` → `loan / (1 - maintenance)`.
    3. `sharpe(returns, risk_free=0.0)` → use `statistics.mean` and `statistics.pstdev`.
    4. `simulate_price(V, P0, P1, kappa, phi, steps)` → a list of prices `[P0, P1, ...]` with `steps` new prices added.
    5. `max_overshoot(prices, V)` → `max(abs(p - V)) / V` over the prices after the first two.
  starter: |-
    import statistics

    def levered_return(asset_return, leverage, borrow_rate=0.0):
        raise NotImplementedError

    def margin_call_price(loan_per_share, maintenance):
        raise NotImplementedError

    def sharpe(returns, risk_free=0.0):
        raise NotImplementedError

    def simulate_price(V, P0, P1, kappa, phi, steps):
        raise NotImplementedError

    def max_overshoot(prices, V):
        raise NotImplementedError
  tests:
    - |-
      assert abs(levered_return(0.10, 5) - 0.5) < 1e-12 and abs(levered_return(-0.10, 5) + 0.5) < 1e-12
      assert levered_return(-0.30, 5) == -1.0
      assert abs(levered_return(0.10, 2, 0.04) - 0.16) < 1e-12
      assert abs(margin_call_price(50, 0.25) - 66.6667) < 1e-3
    - assert abs(sharpe([0.1, 0.0, 0.1, 0.0], 0.01) - (0.05 - 0.01) / 0.05) < 1e-12
    - |-
      calm = simulate_price(100, 100, 101, 0.2, 0.1, 200)
      assert abs(calm[-1] - 100) < 1e-6 and max_overshoot(calm, 100) < 0.02
      wild = simulate_price(100, 100, 101, 0.01, 0.99, 200)
      assert max_overshoot(wild, 100) > 0.08                         # trend-chasing amplifies a 1% nudge
      assert max_overshoot(wild, 100) > 3 * max_overshoot(calm, 100)
subject: Economics (Intermediate)
title: Practice - Leverage, Margin Calls and a Bubble
---

# Practice: Leverage, Margin Calls and a Bubble

> Hands-on companion to *Financial Markets, Risk, and Bubbles*.

### Leverage

```text
leverage = position / own equity
equity return = leverage × asset return − (leverage − 1) × borrowing rate
```

(It is floored at −100%: you can't lose more than everything in a simple
account, though in reality you can end up owing money.)

### Margin calls

Buy at price `P0` with a loan of `L` per share. With maintenance margin `m`,
equity `(P − L)` must stay at least `m·P`:

```text
margin-call price = L / (1 − m)
```

### Risk-adjusted return

```text
Sharpe = (mean return − risk-free) / standard deviation
```

### A toy bubble

You'll simulate a market where a fraction of traders are **trend-followers**:

```text
P_next = P + κ·(V − P) + φ·(P − P_prev)
```

Value investors pull the price toward value `V` (strength κ). Trend-followers
push it in the direction it last moved (strength φ). With φ small the price
settles at V almost at once. When trend-chasing dominates (φ near 1, κ tiny), a
1% nudge grows into a long boom and bust that overshoots V by about 9%, and is
still swinging hundreds of periods later. You'll measure the peak overshoot.
