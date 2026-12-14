---
created: "2026-12-14"
id: practice-ownership-dividends-and-dilution
source: meari-course
study:
  answer: |-
    def ownership(shares, outstanding):
        if outstanding <= 0 or shares < 0 or shares > outstanding:
            raise ValueError("need 0 <= shares <= outstanding and outstanding > 0")
        return shares / outstanding

    def dividend_income(div_per_share, shares, payments_per_year=1):
        return div_per_share * shares * payments_per_year

    def dividend_yield(annual_div, price):
        if price <= 0:
            raise ValueError("price must be positive")
        return annual_div / price

    def total_return(buy, sell, dividends_per_share=0.0):
        return (sell - buy + dividends_per_share) / buy

    def ownership_after_issue(shares, outstanding, new_shares):
        return ownership(shares, outstanding + new_shares)

    def ipo(founder_shares, new_shares, price):
        total = founder_shares + new_shares
        return {"raised": new_shares * price, "outstanding": total, "founder_pct": founder_shares / total}

    def payout_waterfall(cash, preferred_shares, preferred_div, common_shares):
        owed = preferred_shares * preferred_div
        if cash <= owed:
            per_pref = cash / preferred_shares if preferred_shares else 0.0
            return per_pref, 0.0
        per_common = (cash - owed) / common_shares if common_shares else 0.0
        return (preferred_div if preferred_shares else 0.0), per_common
  hint: In the waterfall, compute what preferred is owed first; if cash doesn't cover it, preferred split the cash and common get 0.
  kind: code
  lang: python
  prompt: |-
    Implement the basic shareholder arithmetic. Percentages are returned as fractions (0.04 means 4%).

    1. `ownership(shares, outstanding)` — your fraction of the company. Raise `ValueError` if `outstanding <= 0`
       or `shares > outstanding` or `shares < 0`.
    2. `dividend_income(div_per_share, shares, payments_per_year=1)` — yearly cash received.
    3. `dividend_yield(annual_div, price)` — raise `ValueError` if `price <= 0`.
    4. `total_return(buy, sell, dividends_per_share=0.0)` — `(sell - buy + dividends) / buy`.
    5. `ownership_after_issue(shares, outstanding, new_shares)` — ownership after the company issues `new_shares`.
    6. `ipo(founder_shares, new_shares, price)` → dict with keys `raised`, `outstanding`, `founder_pct`.
    7. `payout_waterfall(cash, preferred_shares, preferred_div, common_shares)` → `(per_preferred, per_common)`:
       preferred holders are paid up to `preferred_div` each first, and the remainder is split across common shares.
  starter: |-
    def ownership(shares, outstanding):
        raise NotImplementedError

    def dividend_income(div_per_share, shares, payments_per_year=1):
        raise NotImplementedError

    def dividend_yield(annual_div, price):
        raise NotImplementedError

    def total_return(buy, sell, dividends_per_share=0.0):
        raise NotImplementedError

    def ownership_after_issue(shares, outstanding, new_shares):
        raise NotImplementedError

    def ipo(founder_shares, new_shares, price):
        raise NotImplementedError

    def payout_waterfall(cash, preferred_shares, preferred_div, common_shares):
        raise NotImplementedError
  tests:
    - |-
      assert abs(ownership(1000, 1_000_000) - 0.001) < 1e-15
      assert abs(ownership_after_issue(1000, 1_000_000, 250_000) - 0.0008) < 1e-15
      for bad in ((5, 0), (11, 10), (-1, 10)):
          try:
              ownership(*bad)
          except ValueError:
              pass
          else:
              raise AssertionError(f"ownership{bad} should raise")
    - |-
      assert dividend_income(0.50, 100, payments_per_year=4) == 200.0
      assert abs(dividend_yield(2.0, 50.0) - 0.04) < 1e-12
      assert abs(total_return(50, 54, 2.0) - 0.12) < 1e-12
      assert abs(total_return(50, 45) + 0.10) < 1e-12
      try:
          dividend_yield(1.0, 0)
      except ValueError:
          pass
      else:
          raise AssertionError("zero price must raise")
    - |-
      r = ipo(8_000_000, 2_000_000, 25.0)
      assert r == {"raised": 50_000_000.0, "outstanding": 10_000_000, "founder_pct": 0.8}, r
    - |-
      assert payout_waterfall(3_000_000, 100_000, 5.0, 1_000_000) == (5.0, 2.5)
      p, c = payout_waterfall(400_000, 100_000, 5.0, 1_000_000)
      assert (p, c) == (4.0, 0.0), (p, c)
      assert payout_waterfall(500_000, 100_000, 5.0, 1_000_000) == (5.0, 0.0)
      assert payout_waterfall(1_000_000, 0, 5.0, 500_000) == (0.0, 2.0)     # no preferred at all
subject: Introduction to Stocks and Stock Trading
title: Practice - Ownership, Dividends and Dilution
---

# Practice: Ownership, Dividends and Dilution

> Hands-on companion to *What a Stock Is*, *Shareholders, Ownership, and
> Dividends* and *Common vs Preferred Stock*.

Everything in this module boils down to a handful of formulas. Writing them as
code makes you notice the details — like *dividends per quarter vs per year*, or
*who gets paid first*.

```text
ownership %        = your shares / shares outstanding
dividend income    = dividend per share × shares
dividend yield     = annual dividend per share / price
total return       = (sell − buy + dividends per share) / buy
after issuing k new shares:   ownership = your shares / (outstanding + k)
```

### The payout waterfall

When a company distributes cash, **preferred** shareholders are paid their fixed
dividend first; whatever is left (if anything) goes to **common** shareholders,
split equally per share. If there isn't enough for the preferred dividend, the
preferred holders share whatever there is and common holders get nothing.

### Worked check

Owning 1,000 of 1,000,000 shares → 0.1%. After 250,000 new shares → 0.08%. A
\$50 stock paying \$0.50 a quarter yields \$2 / \$50 = 4% a year.

Round money to cents **only when displaying**, never in the middle of a
calculation — rounding early accumulates errors. The tests compare with a small
tolerance instead.
