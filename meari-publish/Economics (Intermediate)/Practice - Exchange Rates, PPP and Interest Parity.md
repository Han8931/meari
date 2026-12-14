---
created: "2026-12-14"
id: practice-exchange-rates-ppp-and-interest-parity
source: meari-course
study:
  answer: |-
    def ppp_rate(price_krw, price_usd):
        return price_krw / price_usd

    def won_valuation(ppp, market):
        return ppp / market - 1

    def cross_rate(krw_per_usd, jpy_per_usd):
        return krw_per_usd / jpy_per_usd

    def forward_rate(spot, i_krw, i_usd):
        return spot * (1 + i_krw) / (1 + i_usd)

    def real_rate(nominal, p_us, p_kr):
        return nominal * p_us / p_kr

    def missing_account(current=None, capital=None, financial=None, errors=0.0):
        if [current, capital, financial].count(None) != 1:
            raise ValueError("exactly one account must be missing")
        if current is None:
            return financial - capital - errors
        if capital is None:
            return financial - current - errors
        return current + capital + errors

    def convert(amount, from_ccy, to_ccy, rates):
        return amount / rates[from_ccy] * rates[to_ccy]
  hint: 'Convert everything through USD: amount / rates[from] gives dollars; multiply by rates[to].'
  kind: code
  lang: python
  prompt: |-
    Implement exchange-rate calculations. Rates are KRW per USD unless stated otherwise.

    1. `ppp_rate(price_krw, price_usd)`.
    2. `won_valuation(ppp, market)` → `ppp / market - 1`.
    3. `cross_rate(krw_per_usd, jpy_per_usd)` → KRW per JPY.
    4. `forward_rate(spot, i_krw, i_usd)`.
    5. `real_rate(nominal, p_us, p_kr)` → `nominal * p_us / p_kr`.
    6. `missing_account(current=None, capital=None, financial=None, errors=0.0)` → exactly one of the three accounts is
       None. Return its value so that `current + capital - financial + errors = 0`. (Financial is net outflows, so it
       enters with a minus sign.)
    7. `convert(amount, from_ccy, to_ccy, rates)` → convert via USD. `rates` maps currency → units per USD, and
       `rates["USD"] = 1`.
  starter: |-
    def ppp_rate(price_krw, price_usd):
        raise NotImplementedError

    def won_valuation(ppp, market):
        raise NotImplementedError

    def cross_rate(krw_per_usd, jpy_per_usd):
        raise NotImplementedError

    def forward_rate(spot, i_krw, i_usd):
        raise NotImplementedError

    def real_rate(nominal, p_us, p_kr):
        raise NotImplementedError

    def missing_account(current=None, capital=None, financial=None, errors=0.0):
        raise NotImplementedError

    def convert(amount, from_ccy, to_ccy, rates):
        raise NotImplementedError
  tests:
    - |-
      assert ppp_rate(5500, 5.5) == 1000
      assert abs(won_valuation(1000, 1350) + 0.259259) < 1e-6
      assert abs(cross_rate(1350, 150) - 9.0) < 1e-12
      assert abs(forward_rate(1350, 0.03, 0.045) - 1330.622) < 1e-3
      assert abs(real_rate(1350, 110, 100) - 1485) < 1e-9
    - |-
      assert missing_account(current=50, capital=0) == 50          # surplus → equal net outflow
      assert missing_account(capital=0, financial=-30) == -30      # deficit financed by inflows
      assert missing_account(current=50, financial=45, errors=-5) == 0
      try:
          missing_account(current=1)
      except ValueError:
          pass
      else:
          raise AssertionError("two missing accounts must raise")
    - |-
      r = {"USD": 1, "KRW": 1350, "JPY": 150, "EUR": 0.9}
      assert convert(100, "USD", "KRW", r) == 135_000
      assert abs(convert(10_000, "JPY", "KRW", r) - 90_000) < 1e-9
      assert abs(convert(convert(500, "EUR", "JPY", r), "JPY", "EUR", r) - 500) < 1e-9
subject: Economics (Intermediate)
title: Practice - Exchange Rates, PPP and Interest Parity
---

# Practice: Exchange Rates, PPP and Interest Parity

> Hands-on companion to *Exchange Rates and the Balance of Payments*.

Quote rates as **won per dollar** (KRW/USD), as Korean headlines do.

```text
PPP rate          = price in won / price in dollars   (for the same basket)
valuation of won  = PPP rate / market rate − 1          (negative → won undervalued)
cross rate        KRW/JPY = (KRW/USD) / (JPY/USD)
forward (CIP)     = spot × (1 + i_KRW) / (1 + i_USD)
real exchange rate = nominal × P_US / P_KR
```

### The balance of payments must balance

```text
current account + capital account + financial account + errors = 0
```

Here the financial account counts net **outflows** as positive: a country that
buys more foreign assets than foreigners buy of its own has a positive
financial account. A current-account surplus must be matched by such a net
outflow, and a deficit by a net inflow. You'll fill in the missing account.

### Analogy

A household that spends more than it earns (a current-account deficit) must
borrow or sell assets (a financial inflow). The books always balance.
