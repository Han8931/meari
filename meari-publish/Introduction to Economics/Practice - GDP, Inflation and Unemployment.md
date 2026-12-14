---
created: "2026-12-14"
id: practice-gdp-inflation-and-unemployment
source: meari-course
study:
  answer: |-
    import math

    def gdp(C, I, G, X, M):
        return C + I + G + (X - M)

    def basket_cost(quantities, prices):
        return sum(q * prices[k] for k, q in quantities.items())

    def price_index(quantities, base_prices, prices):
        return 100 * basket_cost(quantities, prices) / basket_cost(quantities, base_prices)

    def inflation(index_before, index_now):
        return index_now / index_before - 1

    def real_growth(nominal, infl):
        return (1 + nominal) / (1 + infl) - 1

    def real_wage_change(wage_growth, infl):
        return real_growth(wage_growth, infl)

    def unemployment_rate(employed, unemployed):
        return unemployed / (employed + unemployed)

    def participation_rate(employed, unemployed, working_age):
        return (employed + unemployed) / working_age

    def annualize(rate, periods_per_year):
        return (1 + rate) ** periods_per_year - 1

    def years_to_halve(infl):
        return math.log(2) / math.log(1 + infl)
  hint: 'Real growth divides: (1 + nominal) / (1 + inflation) - 1. The price index compares the same basket at two sets of prices.'
  kind: code
  lang: python
  prompt: |-
    Implement GDP, price-index and labour-market arithmetic. Rates are fractions (0.05 means 5%).

    1. `gdp(C, I, G, X, M)`.
    2. `basket_cost(quantities, prices)` — two dicts with the same keys.
    3. `price_index(quantities, base_prices, prices)` → `100 * cost(prices) / cost(base_prices)`.
    4. `inflation(index_before, index_now)`.
    5. `real_growth(nominal, infl)` → exact. `real_wage_change(wage_growth, infl)` is the same formula.
    6. `unemployment_rate(employed, unemployed)` and `participation_rate(employed, unemployed, working_age)`.
    7. `annualize(rate, periods_per_year)` → `(1 + rate) ** periods_per_year - 1`.
    8. `years_to_halve(infl)` → years until purchasing power halves: `ln 2 / ln(1 + infl)`.
  starter: |-
    import math

    def gdp(C, I, G, X, M):
        raise NotImplementedError

    def basket_cost(quantities, prices):
        raise NotImplementedError

    def price_index(quantities, base_prices, prices):
        raise NotImplementedError

    def inflation(index_before, index_now):
        raise NotImplementedError

    def real_growth(nominal, infl):
        raise NotImplementedError

    def real_wage_change(wage_growth, infl):
        raise NotImplementedError

    def unemployment_rate(employed, unemployed):
        raise NotImplementedError

    def participation_rate(employed, unemployed, working_age):
        raise NotImplementedError

    def annualize(rate, periods_per_year):
        raise NotImplementedError

    def years_to_halve(infl):
        raise NotImplementedError
  tests:
    - |-
      assert gdp(700, 200, 250, 150, 200) == 1100
      q = {"lunch": 10, "bus": 4}
      assert basket_cost(q, {"lunch": 8, "bus": 30}) == 200
      assert price_index(q, {"lunch": 8, "bus": 30}, {"lunch": 8.5, "bus": 30}) == 102.5
      assert abs(inflation(100, 102.5) - 0.025) < 1e-12
    - |-
      assert abs(real_growth(0.06, 0.04) - 0.0192307) < 1e-6
      assert abs(real_growth(0.60, 0.50) - 0.0666667) < 1e-6           # not 10%!
      assert abs(real_wage_change(0.04, 0.031) - 0.00873) < 1e-5
      assert real_wage_change(0.02, 0.031) < 0
    - |-
      assert unemployment_rate(94, 6) == 0.06
      assert abs(unemployment_rate(94, 5) - 5 / 99) < 1e-12             # discouraged workers lower the rate
      assert abs(participation_rate(94, 6, 160) - 0.625) < 1e-12
      assert abs(annualize(0.003, 12) - 0.0366) < 1e-4 and abs(annualize(0.004, 4) - 0.0161) < 1e-4
      assert abs(years_to_halve(0.07) - 10.24) < 0.01
subject: Introduction to Economics
title: Practice - GDP, Inflation and Unemployment
---

# Practice: GDP, Inflation and Unemployment

> Hands-on companion to *Measuring the Economy with GDP* and *Inflation and
> Unemployment*.

These are the formulas behind most macro headlines:

```text
GDP                 = C + I + G + (X − M)
basket cost         = Σ quantity × price
price index         = 100 × cost now / cost in the base year
inflation           = index_now / index_before − 1
real growth         = (1 + nominal growth) / (1 + inflation) − 1
unemployment rate   = unemployed / (employed + unemployed)
participation rate  = labour force / working-age population
real wage change    = (1 + wage growth) / (1 + inflation) − 1
```

A common trap: "+6% minus 4%" is only **approximately** 2%. The exact
real-growth figure divides; it doesn't subtract. For small numbers the
difference is tiny, but at 50% inflation it is huge.

You'll also handle **annualizing**: a monthly change `m` corresponds to
`(1 + m)^12 − 1` a year, and a quarterly change `q` to `(1 + q)^4 − 1`.
