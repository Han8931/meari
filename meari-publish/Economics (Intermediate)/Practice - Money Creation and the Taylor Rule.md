---
created: "2026-12-14"
id: practice-money-creation-and-the-taylor-rule
source: meari-course
study:
  answer: |-
    def lending_rounds(deposit, rr, rounds, cash_share=0.0):
        out, d = [], deposit
        for _ in range(rounds):
            out.append(d)
            d = d * (1 - rr) * (1 - cash_share)
        return out

    def total_deposits(deposit, rr, rounds, cash_share=0.0):
        return sum(lending_rounds(deposit, rr, rounds, cash_share))

    def money_multiplier(rr, c=0.0):
        return (1 + c) / (rr + c)

    def taylor(r_star, pi, pi_target, gap):
        return r_star + pi + 0.5 * (pi - pi_target) + 0.5 * gap

    def stance(actual, rule_rate):
        if actual > rule_rate + 0.25:
            return "tight"
        if actual < rule_rate - 0.25:
            return "loose"
        return "neutral"

    def bond_price(face, coupon_rate, years, y):
        c = face * coupon_rate
        return sum(c / (1 + y) ** t for t in range(1, years + 1)) + face / (1 + y) ** years
  hint: Each round's new deposit is the previous one times (1 - rr) times (1 - cash_share).
  kind: code
  lang: python
  prompt: |-
    Implement banking and policy arithmetic.

    1. `lending_rounds(deposit, rr, rounds, cash_share=0.0)` → the list of deposits created in each round
       (the first item is `deposit`).
    2. `total_deposits(deposit, rr, rounds, cash_share=0.0)` → the sum of the rounds.
    3. `money_multiplier(rr, c=0.0)` → `(1 + c) / (rr + c)`.
    4. `taylor(r_star, pi, pi_target, gap)` → the policy rate. `stance(actual, rule_rate)` → `"tight"` if actual > rule
       by more than 0.25, `"loose"` if it is lower by more than 0.25, else `"neutral"`.
    5. `bond_price(face, coupon_rate, years, y)` → the price of an annual-coupon bond at yield `y`.
  starter: |-
    def lending_rounds(deposit, rr, rounds, cash_share=0.0):
        raise NotImplementedError

    def total_deposits(deposit, rr, rounds, cash_share=0.0):
        raise NotImplementedError

    def money_multiplier(rr, c=0.0):
        raise NotImplementedError

    def taylor(r_star, pi, pi_target, gap):
        raise NotImplementedError

    def stance(actual, rule_rate):
        raise NotImplementedError

    def bond_price(face, coupon_rate, years, y):
        raise NotImplementedError
  tests:
    - |-
      r = lending_rounds(1000, 0.1, 3)
      assert [round(x, 6) for x in r] == [1000, 900, 810]
      assert abs(total_deposits(1000, 0.1, 500) - 10_000) < 1e-6
      assert total_deposits(1000, 0.1, 500, cash_share=0.2) < 4000     # cash leakage shrinks it a lot
      assert money_multiplier(0.1) == 10 and abs(money_multiplier(0.1, 0.2) - 4) < 1e-12
    - |-
      assert taylor(1, 4, 2, -1) == 5.5
      assert abs((taylor(1, 5, 2, 0) - taylor(1, 4, 2, 0)) - 1.5) < 1e-12    # the Taylor principle
      assert stance(4.5, 5.5) == "loose" and stance(6.0, 5.5) == "tight" and stance(5.6, 5.5) == "neutral"
    - |-
      assert abs(bond_price(1000, 0.05, 10, 0.05) - 1000) < 1e-9             # coupon = yield → par
      assert bond_price(1000, 0.05, 10, 0.06) < 1000 < bond_price(1000, 0.05, 10, 0.04)
      short = 1000 - bond_price(1000, 0.05, 2, 0.06)
      long_ = 1000 - bond_price(1000, 0.05, 30, 0.06)
      assert long_ > 4 * short                                              # long bonds swing far more
subject: Economics (Intermediate)
title: Practice - Money Creation and the Taylor Rule
---

# Practice: Money Creation and the Taylor Rule

> Hands-on companion to *How Banks Create Money* and *The Tools of Modern
> Monetary Policy*.

### Lending rounds

A first deposit `D`. Each bank keeps the reserve ratio `rr` and lends the
rest. Borrowers keep a fraction of each loan as cash, `cash_share`, and
deposit the rest. Simulate round by round:

```text
deposit_k → reserves = rr·deposit_k,  loan_k = deposit_k − reserves
next deposit = loan_k × (1 − cash_share)
```

With no cash leakage, total deposits approach `D / rr`.

### The money multiplier with cash

With `c` = cash / deposits, `m = (1 + c) / (rr + c)`. (Note that `c` here is a
**ratio** to deposits, not the share of each loan held as cash.)

### The Taylor rule

```text
i = r* + π + 0.5·(π − π*) + 0.5·gap
```

The **Taylor principle**: the policy rate should rise by **more** than one
point for each point of inflation, so that the **real** rate rises and cools
the economy. You'll check that the rule has a slope of 1.5 in π.

### Bond prices

A central bank buying bonds (QE) pushes their prices up and yields down. A
bond's price is the present value of its payments:

```text
price = Σ coupon / (1 + y)^t  +  face / (1 + y)^n
```
