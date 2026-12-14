---
created: "2026-12-14"
id: practice-why-diversification-works
source: meari-course
study:
  answer: |-
    import math, random, statistics

    def portfolio_vol(n, sigma, rho):
        return math.sqrt(sigma ** 2 / n + (1 - 1 / n) * rho * sigma ** 2)

    def vol_floor(sigma, rho):
        return sigma * math.sqrt(rho)

    def stocks_needed(sigma, rho, within):
        target = vol_floor(sigma, rho) * (1 + within)
        n = 1
        while portfolio_vol(n, sigma, rho) > target:
            n += 1
        return n

    def simulate_portfolio_vol(n, years, seed, market_sd=0.15, company_sd=0.25):
        rng = random.Random(seed)
        rets = []
        for _ in range(years):
            m = rng.gauss(0, market_sd)
            rets.append(sum(m + rng.gauss(0, company_sd) for _ in range(n)) / n)
        return statistics.pstdev(rets)

    def worst_single_loss(n):
        return 1 / n
  hint: 'simulate: for each year draw ONE market shock shared by all n stocks, plus n independent company shocks; average them.'
  kind: code
  lang: python
  prompt: |-
    Quantify diversification.

    1. `portfolio_vol(n, sigma, rho)` → the formula's volatility for `n` equal-weight stocks.
    2. `vol_floor(sigma, rho)` → `sigma * sqrt(rho)`.
    3. `stocks_needed(sigma, rho, within)` → the smallest `n` whose portfolio vol is within `within`
       (as a fraction, e.g. 0.05 = 5%) of the floor: `portfolio_vol(n) <= floor * (1 + within)`.
    4. `simulate_portfolio_vol(n, years, seed, market_sd=0.15, company_sd=0.25)`. Each year, draw one market shock
       `rng.gauss(0, market_sd)` and, for each of the `n` stocks, a company shock `rng.gauss(0, company_sd)`.
       A stock's return is `market + company`, and the portfolio return is the average across stocks.
       Return the population std of the yearly portfolio returns. Use `rng = random.Random(seed)`.
    5. `worst_single_loss(n)` → the fraction lost if one of `n` equal holdings goes to zero.
  starter: |-
    import math, random, statistics

    def portfolio_vol(n, sigma, rho):
        raise NotImplementedError

    def vol_floor(sigma, rho):
        raise NotImplementedError

    def stocks_needed(sigma, rho, within):
        raise NotImplementedError

    def simulate_portfolio_vol(n, years, seed, market_sd=0.15, company_sd=0.25):
        raise NotImplementedError

    def worst_single_loss(n):
        raise NotImplementedError
  tests:
    - |-
      assert abs(portfolio_vol(1, 0.3, 0.3) - 0.3) < 1e-12
      assert abs(portfolio_vol(10, 0.3, 0.3) - 0.1825) < 1e-4
      assert abs(portfolio_vol(30, 0.3, 0.3) - 0.1706) < 1e-4
      assert abs(vol_floor(0.3, 0.3) - 0.16432) < 1e-4
      assert all(portfolio_vol(n, 0.3, 0.3) > vol_floor(0.3, 0.3) for n in (1, 10, 100, 10000))
      assert abs(portfolio_vol(50, 0.3, 1.0) - 0.3) < 1e-12       # perfectly correlated: no benefit
    - |-
      n5 = stocks_needed(0.3, 0.3, 0.05)
      assert portfolio_vol(n5, 0.3, 0.3) <= vol_floor(0.3, 0.3) * 1.05 < portfolio_vol(n5 - 1, 0.3, 0.3)
      assert 20 <= n5 <= 30, n5
    - |-
      one = simulate_portfolio_vol(1, 4000, seed=1)
      many = simulate_portfolio_vol(100, 4000, seed=1)
      import math
      assert abs(one - math.sqrt(0.15 ** 2 + 0.25 ** 2)) < 0.02, one     # ≈ 29%
      assert abs(many - 0.15) < 0.01, many                                  # → the market's 15%: company risk is gone
      assert worst_single_loss(1) == 1.0 and worst_single_loss(50) == 0.02
subject: Introduction to Stocks and Stock Trading
title: Practice - Why Diversification Works
---

# Practice: Why Diversification Works

> Hands-on companion to *Diversification and Risk*.

### The formula

For *n* equally weighted stocks, each with volatility σ, every pair having
correlation ρ:

```text
portfolio variance = σ²/n + (1 − 1/n)·ρ·σ²
portfolio vol      = √(portfolio variance)
floor as n → ∞     = σ·√ρ
```

### A simulation that shows *why*

Model each stock's yearly return as the sum of two parts:

```text
return_i = market shock (shared by all stocks) + company shock (its own)
```

Averaging many stocks averages the company shocks towards zero (they cancel),
but the market shock is the same for everyone and never cancels. That's the
whole story of systematic vs company-specific risk, and you'll see it in
numbers.

### Analogy: noisy guests at a party

Each guest chats at random (company noise); the music (market) is the same for
everyone. With many guests the random chatter blurs into a steady hum, but you
can never talk over the music. Diversification removes the chatter, not the
music.

### The worst case

With one stock, a single bankruptcy can wipe out 100%. With 50 equal holdings, a
single bankruptcy costs 2%. You'll write that too.
