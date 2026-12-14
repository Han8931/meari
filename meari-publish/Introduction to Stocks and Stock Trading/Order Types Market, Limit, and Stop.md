---
created: "2026-06-18"
id: order-types-market-limit-and-stop
source: meari-course
study:
  answer: |
    When you place a trade you tell your broker not just what to buy or sell, but how. The three basic order types are market, limit, and stop.

    A market order says fill it now at the best available price. It almost always executes right away, but you accept whatever the current price is, which might be slightly different from what you saw a moment ago. Use a market order when getting the trade done quickly matters more than the exact price, usually with liquid stocks.

    A limit order lets you set your own price. A buy limit fills only at your price or lower; a sell limit fills only at your price or higher. For example, a buy limit at $50 will not pay more than $50. The trade-off is that it might never fill if the stock never reaches your price. Use a limit order when you care about the exact price and are willing to wait.

    A stop order, often a stop-loss, stays inactive until the price crosses a level you set, then it triggers. A beginner might set a stop-loss to sell automatically if a stock falls to a chosen price, limiting losses while they are away from the screen.
  kind: essay
  prompt: Explain market, limit, and stop orders and describe when a beginner would reasonably choose each one.
subject: Introduction to Stocks and Stock Trading
title: 'Order Types: Market, Limit, and Stop'
---

## Quick Summary
When you trade, you choose an **order type** that tells your broker how to handle the trade. A **market order** fills right away at the current price. A **limit order** fills only at your chosen price or better. A **stop order** (often a **stop-loss**) sits quietly until the price crosses a level you set, then it triggers.

Buying or selling a stock involves more than just picking a company. You also tell your broker *how* to handle the trade by choosing an **order type**. The three basics every beginner should know are market, limit, and stop orders.

A **market order** means: buy or sell right now at the best price available. It almost always fills immediately. The catch is that you accept whatever the current price happens to be, which could be a few cents different from the number you saw a second earlier. For example, you might expect to pay $20.05 (the ask you read about in [[The Bid, the Ask, and the Spread]]) but get filled at $20.07 if prices shift. Use a market order when getting it done quickly matters more than the exact price, and ideally with liquid stocks.

A **limit order** lets you name your own price. A buy limit fills only at your price *or lower*, and a sell limit fills only at your price *or higher*. Say you place a buy limit at **$50**: you will never pay more than $50, but if the stock stays above $50, your order may never fill. Use a limit order when the exact price matters to you and you are willing to wait.

A **stop order**, most commonly a **stop-loss**, stays inactive until the price crosses a level you choose, and only then does it trigger. Imagine you own a stock at $100 and set a stop-loss at $90. If the price drops to $90, the order activates and sells, helping limit your loss even if you are away from your screen.

As a rough guide: market orders for speed, limit orders for price control, and stop orders to protect yourself automatically. These tools connect closely to the ideas in [[Managing Risk and Avoiding Common Beginner Mistakes]].

## Going deeper

### Analogy: shopping instructions to a friend

* **Market order:** "Buy me that jacket, whatever it costs." Done fast — but you
  might be surprised by the price.
* **Limit order:** "Buy it only if it's €80 or less." You might come home with
  nothing.
* **Stop order:** "If it ever drops to €60, sell my old one immediately." It waits
  quietly, then acts as a market order once triggered.

### Worked examples

Order book: asks 100 @ \$20.05, 200 @ \$20.08, 500 @ \$20.15.

* **Market buy 250 shares** → 100 @ 20.05 + 150 @ 20.08 → average
  (2,005 + 3,012) / 250 = **\$20.068**.
* **Limit buy 250 @ \$20.06** → only the 100 @ 20.05 fill now; **150 shares wait**
  in the book as a new bid at \$20.06.
* **Limit buy @ \$19.90** → nothing fills; the order rests until a seller comes down.

**Stop-loss gap risk.** You own a stock at \$100 with a stop at \$90. Bad news
comes out overnight and the stock **opens at \$80**. The stop triggers — but it
becomes a market order and sells near \$80, not \$90. A stop limits losses in
normal trading; it can't guarantee a price when the market jumps.

### When to use which

| Goal | Order |
|---|---|
| Must trade now, liquid stock | Market |
| Price matters, can wait | Limit |
| Automatic exit if things go wrong | Stop (stop-loss) |

**Try it:** *Practice — An Order Book Simulator* implements all three.
