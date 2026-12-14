---
created: "2026-06-18"
id: the-bid-the-ask-and-the-spread
source: meari-course
study:
  answer: |
    For any stock there are two prices showing at once. The bid is the highest price that buyers are currently willing to pay. The ask (sometimes called the offer) is the lowest price that sellers are currently willing to accept. They are almost never the same number, and the gap between them is called the spread.

    Here is a concrete example. Suppose a stock shows a bid of $20.00 and an ask of $20.05. A buyer wanting it immediately pays the ask of $20.05, while a seller wanting out immediately gets the bid of $20.00. The spread is $0.05. That five-cent gap is a kind of hidden cost: if you buy at $20.05 and instantly sell at $20.00, you lose five cents per share even though the stock did not move.

    The size of the spread is tied to liquidity, which means how easily a stock can be bought or sold. Popular, heavily traded stocks have many buyers and sellers, so their spreads are tiny, often a penny. Thinly traded stocks have few participants, so spreads are wider and trading them costs more. Beginners are usually better off in highly liquid stocks.
  kind: essay
  prompt: Define the bid, the ask, and the spread, explain why the spread is a hidden cost, and connect spread size to liquidity using a numeric example.
subject: Introduction to Stocks and Stock Trading
title: The Bid, the Ask, and the Spread
---

## Quick Summary
For every stock there are two live prices at once. The **bid** is the highest price buyers will pay, and the **ask** is the lowest price sellers will accept. The gap between them is the **spread**, a kind of hidden cost. Smaller spreads go with high **liquidity**, meaning the stock is easy to buy and sell.

When you look up a stock, you will notice it does not have just one price. It actually shows two prices side by side, and understanding them helps you avoid surprises.

The **bid** is the highest price that buyers are currently willing to pay for the stock. The **ask** (also called the **offer**) is the lowest price that sellers are currently willing to accept. These two numbers are almost never equal. The seller wants a little more, the buyer wants to pay a little less, and the gap between them is called the **spread**.

Let's use a concrete example. Imagine a stock shows a bid of **$20.00** and an ask of **$20.05**. If you want to buy right away, you pay the ask, $20.05. If you want to sell right away, you receive the bid, $20.00. The spread here is $20.05 minus $20.00, which equals **$0.05**, or five cents.

Why does this matter? The spread is a kind of **hidden cost**. Suppose you buy one share at $20.05 and then instantly sell it at $20.00, with no change in the stock itself. You still lose five cents. The price has to move up past the spread before you even break even.

The size of the spread depends on **liquidity**, which means how easily a stock can be bought or sold. A popular, heavily traded stock has crowds of buyers and sellers, so its spread might be just a penny. A thinly traded stock has few participants, so its spread is wider and trading it costs more. As a beginner, you are usually better off sticking to highly liquid stocks.

These bid and ask prices come from the exchange you read about in [[Stock Exchanges and the Market]], and the spread plays a role when you choose between the different [[Order Types: Market, Limit, and Stop]].

## Going deeper

### Analogy: a currency-exchange booth

At an airport booth the sign says "We buy dollars at 1,300 won, we sell at
1,360." If you change money and immediately change it back, you lose the
difference. The booth's two prices are the **bid** and the **ask**; the gap is
how the booth gets paid. Stock market makers work the same way, just with far
smaller gaps on popular stocks.

### Spread as a percentage

Cents can mislead — measure the spread relative to price:

```text
mid price  = (bid + ask) / 2
spread %   = (ask − bid) / mid
```

* Big, popular stock: bid \$100.00, ask \$100.01 → spread ≈ **0.01%**.
* Tiny, rarely traded stock: bid \$4.00, ask \$4.20 → spread ≈ **4.9%**.

Buying and immediately selling the tiny stock would cost almost 5% — you need
a 5% gain just to break even.

### Depth: the spread isn't the whole story

The quote shows only the *best* prices and their sizes. If you want 1,000 shares
but only 100 are offered at the ask, the rest fill at worse prices further up
the order book. Your **average** price ends up above the quoted ask — this is
called **slippage**, and it's why big orders in thin stocks are expensive.

**Try it:** the order book practice computes mid price, spread % and the average
fill price of a large market order.
