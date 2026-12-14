---
created: "2026-06-18"
id: stock-charts-and-basic-trends
source: meari-course
study:
  answer: |
    A stock chart is a picture of a stock's price over time. The simplest kind is a line chart: the horizontal axis is time and the vertical axis is price, and the line connects each price as the days pass. You can change the timeframe, looking at one day, one month, one year, or many years, and the same stock can look very different depending on which you choose.

    Charts help you spot a trend, the general direction the price is heading. An uptrend is a series of higher highs and higher lows, meaning the price is climbing overall. A downtrend is the opposite, drifting lower. A sideways trend means the price is mostly flat, bouncing in a range.

    Candlestick charts pack more detail into each bar, showing the open, close, high, and low for a period, but at a glance the color still just tells you up or down. A moving average is a smoothing tool: it averages recent prices into one gentle line so the trend is easier to see through the daily noise.

    The most important caution is this. A chart shows only what already happened. It is history, not a promise. Past patterns can break at any time, so charts are a guide, never a guarantee.
  kind: essay
  prompt: Explain what a stock chart shows, how to spot an uptrend, downtrend, and sideways trend, and why charts cannot predict the future.
subject: Introduction to Stocks and Stock Trading
title: Stock Charts and Basic Trends
---

## Quick Summary
A **stock chart** is simply a picture of a stock's price over time. It helps you see at a glance whether a stock has been rising, falling, or staying flat. Charts are useful for spotting **trends**, but remember they show the past, not the future.

The simplest chart is a **line chart**. Time runs along the bottom (the horizontal axis) and price runs up the side (the vertical axis). A line connects the price at each point in time, so you can follow the stock's journey from left to right. If the line ends higher than it started, the stock rose over that stretch.

You can also choose a **timeframe**, which is how much history the chart shows. You might look at one day, one month, one year, or even ten years. The same stock can look calm on a one-year chart but jumpy on a one-day chart, so always notice which timeframe you are viewing.

Charts make it easier to see a **trend**, the general direction the price is heading:

- An **uptrend** is when the price is climbing overall, making higher peaks and higher dips over time.
- A **downtrend** is the opposite: the price drifts lower, with lower peaks and lower dips.
- A **sideways trend** means the price is mostly flat, bouncing within a range without clearly going up or down.

You may also see **candlestick charts**. Instead of a single line, each period is drawn as a little bar, or candle, that shows the open, high, low, and close for that period. There is more detail packed in, but at a glance the color is the main message: one color means the price finished up, the other means it finished down.

A **moving average** is a smoothing tool. It takes the average of recent prices, say the last 50 days, and draws that as one gentle line. Because it blends many days together, it irons out the daily jiggles and makes the underlying trend easier to spot.

Here is the most important caution for a beginner. A chart only shows what **already happened**. It is a record of the past, not a promise about the future. A stock that has gone up for months can fall tomorrow, and a pattern that worked before can stop working at any time. Use charts as one helpful clue, never as a crystal ball. To understand what actually pushes prices around, see [[What Moves a Stock's Price]], and for the numbers behind a single moment in time, see [[Reading a Stock Quote and Ticker]].

## Going deeper

### Analogy: a heart-rate monitor

A one-day chart is like a heart-rate trace during a jog — jumpy. A ten-year
chart is like your resting heart rate over a decade — smooth trends emerge. Same
heart, different zoom. Always check the timeframe before reacting.

### Moving averages, concretely

A **simple moving average** (SMA) of length *n* at day *t* is the average of the
last *n* closing prices.

```text
prices:  10 11 12 13 14
SMA(3):   –  – 11 12 13
```

Traders often watch two: a short one (e.g. 50 days) and a long one (200 days).
When the short crosses **above** the long, some call it a bullish signal; below,
bearish. These signals **lag** (they only confirm what already happened) and
produce many false alarms in sideways markets.

### Linear vs logarithmic scale

On long charts, a move from \$10 to \$20 (+100%) looks tiny next to \$100 to \$200
(also +100%) on a normal scale. A **log scale** makes equal percentage moves look
equal — use it for multi-year charts.

### The honest caution

Patterns look obvious in hindsight. Before trusting any chart rule, ask: would it
have worked *before* I knew how the story ended? The exercise lets you test a
simple rule on data.

**Try it:** *Practice — Quotes, Moving Averages and Trends*.
