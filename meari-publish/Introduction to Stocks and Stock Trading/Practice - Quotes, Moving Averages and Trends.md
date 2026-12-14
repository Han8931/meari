---
created: "2026-12-14"
id: practice-quotes-moving-averages-and-trends
source: meari-course
study:
  answer: |-
    import statistics

    def day_change(last, prev_close):
        d = last - prev_close
        return d, d / prev_close

    def range_position(last, low52, high52):
        if high52 == low52:
            return 0.0
        return min(1.0, max(0.0, (last - low52) / (high52 - low52)))

    def relative_volume(today, history):
        return today / statistics.mean(history)

    def sma(prices, n):
        out, total = [], 0.0
        for i, p in enumerate(prices):
            total += p
            if i >= n:
                total -= prices[i - n]
            out.append(total / n if i >= n - 1 else None)
        return out

    def crossovers(prices, short, long):
        s, l = sma(prices, short), sma(prices, long)
        out = []
        for i in range(1, len(prices)):
            if None in (s[i - 1], l[i - 1], s[i], l[i]):
                continue
            if s[i - 1] <= l[i - 1] and s[i] > l[i]:
                out.append((i, "golden"))
            elif s[i - 1] >= l[i - 1] and s[i] < l[i]:
                out.append((i, "death"))
        return out

    def trend(highs, lows):
        pairs = list(zip(highs, highs[1:])), list(zip(lows, lows[1:]))
        if all(b > a for a, b in pairs[0]) and all(b > a for a, b in pairs[1]):
            return "up"
        if all(b < a for a, b in pairs[0]) and all(b < a for a, b in pairs[1]):
            return "down"
        return "sideways"

    def backtest_ma(prices, short, long):
        s, l = sma(prices, short), sma(prices, long)
        wealth = 1.0
        for i in range(len(prices) - 1):
            if s[i] is not None and l[i] is not None and s[i] > l[i]:
                wealth *= prices[i + 1] / prices[i]
        return wealth
  hint: 'sma: keep a running total; add the new price, subtract prices[i-n] once i >= n, and emit total/n from i = n-1.'
  kind: code
  lang: python
  prompt: |-
    Implement quote and chart helpers.

    1. `day_change(last, prev_close)` → `(dollars, fraction)`.
    2. `range_position(last, low52, high52)` → 0 at the low, 1 at the high (clamped to [0, 1]).
    3. `relative_volume(today, history)` → today / mean(history).
    4. `sma(prices, n)` → list the same length as `prices`, with `None` for the first `n-1` entries, then rolling means.
       It must be O(len): keep a running sum.
    5. `crossovers(prices, short, long)` → list of `(index, "golden"|"death")`. A golden cross is at index `i` where both
       SMAs exist at `i-1` and `i`, `short<=long` at `i-1` and `short>long` at `i`. A death cross is the mirror image.
    6. `trend(highs, lows)` → `"up"` if every high and every low is strictly greater than the previous one,
       `"down"` if every high and every low is strictly smaller, else `"sideways"`.
    7. `backtest_ma(prices, short, long)` → growth of $1 when you hold the stock on day `i+1` only if the short SMA is
       above the long SMA on day `i` (otherwise cash earning 0).
  starter: |-
    import statistics

    def day_change(last, prev_close):
        raise NotImplementedError

    def range_position(last, low52, high52):
        raise NotImplementedError

    def relative_volume(today, history):
        raise NotImplementedError

    def sma(prices, n):
        raise NotImplementedError

    def crossovers(prices, short, long):
        raise NotImplementedError

    def trend(highs, lows):
        raise NotImplementedError

    def backtest_ma(prices, short, long):
        raise NotImplementedError
  tests:
    - |-
      d, f = day_change(50.0, 48.5)
      assert abs(d - 1.5) < 1e-12 and abs(f - 1.5 / 48.5) < 1e-12
      assert abs(range_position(50, 35, 62) - 15 / 27) < 1e-12
      assert range_position(70, 35, 62) == 1.0 and range_position(30, 35, 62) == 0.0
      assert relative_volume(2_000_000, [400_000, 500_000, 600_000]) == 4.0
    - |-
      assert sma([10, 11, 12, 13, 14], 3) == [None, None, 11.0, 12.0, 13.0]
      import time
      t0 = time.time(); sma(list(range(300000)), 200); assert time.time() - t0 < 1.0, "sma must be O(n)"
    - |-
      prices = [10] * 5 + [11, 12, 13, 14, 15] + [14, 13, 12, 11, 10, 9]
      x = crossovers(prices, 2, 4)
      kinds = [k for _, k in x]
      assert kinds == ["golden", "death"], x
      assert trend([10, 12, 14], [8, 9, 11]) == "up" and trend([14, 12, 10], [9, 8, 7]) == "down"
      assert trend([10, 12, 11], [8, 9, 7]) == "sideways"
    - |-
      up = [100 * 1.01 ** i for i in range(120)]
      assert backtest_ma(up, 5, 20) > 1.5                    # trend-following captures a steady trend
      chop = [100 + (5 if (i // 3) % 2 else -5) for i in range(120)]
      assert backtest_ma(chop, 2, 5) < 1.0                   # and gets whipsawed in a choppy, sideways market
subject: Introduction to Stocks and Stock Trading
title: Practice - Quotes, Moving Averages and Trends
---

# Practice: Quotes, Moving Averages and Trends

> Hands-on companion to *Reading a Stock Quote and Ticker* and *Stock Charts and
> Basic Trends*.

You'll turn the numbers on a quote and a chart into functions:

* **Day change** in dollars and percent from the previous close.
* **52-week position**: where the price sits between the year's low (0) and high (1).
* **Relative volume**: today's volume divided by the average of recent days —
  above ~2 means unusual activity.
* **Simple moving average** of length *n*.
* **Crossovers**: days when a short moving average crosses above (*golden
  cross*) or below (*death cross*) a long one.
* **Trend** from swing points: higher highs and higher lows → uptrend; lower
  highs and lower lows → downtrend; otherwise sideways.

### Testing a rule honestly

The last function backtests a simple rule: *hold the stock only while the short
average is above the long one*. On a trending series it helps; on a choppy,
sideways series it gets whipsawed. Don't take a chart rule on faith; measure it.
