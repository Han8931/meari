---
created: "2026-06-18"
id: stock-exchanges-and-the-market
source: meari-course
study:
  answer: |
    A stock exchange is an organized marketplace where shares of companies are bought and sold. In the United States the two biggest are the New York Stock Exchange (NYSE) and the Nasdaq. When people say "the market," they do not mean one building or one person. They mean the huge crowd of buyers and sellers whose orders come together on these exchanges to set prices.

    Trades happen during set trading hours. For US exchanges the regular session runs from 9:30 a.m. to 4:00 p.m. Eastern Time on weekdays, and the exchanges are closed on weekends and holidays.

    An important idea for beginners is that you usually do not buy shares from the company itself. After a company first sells its shares, those shares trade between investors on what is called the secondary market. So if you buy one share of a company, you are almost always buying it from another investor who wants to sell, not from the company. The exchange simply matches your buy order with someone else's sell order at an agreed price.
  kind: essay
  prompt: What is a stock exchange, what do people mean by "the market," and why do you usually not buy shares directly from the company?
subject: Introduction to Stocks and Stock Trading
title: Stock Exchanges and the Market
---

## Quick Summary
A **stock exchange** is an organized marketplace where shares are bought and sold, like the **NYSE** and the **Nasdaq**. When people say "the market," they mean the enormous crowd of buyers and sellers whose orders meet on these exchanges. Trading happens during set hours, and you almost always buy shares from other investors rather than from the company itself.

A **stock exchange** is a place, today mostly an electronic system, where people trade shares of companies. The two largest in the United States are the **New York Stock Exchange (NYSE)** and the **Nasdaq**. Think of an exchange as a giant, well-organized matchmaking service: it connects people who want to buy a stock with people who want to sell it.

When you hear someone say "**the market** went up today," they are not talking about a single store or person. They mean the whole crowd of buyers and sellers. Prices are set by what this crowd is willing to pay and accept. If many people want to buy a stock and few want to sell, the price tends to rise; if many want to sell and few want to buy, the price tends to fall.

Exchanges are only open during certain **trading hours**. The regular US session runs from 9:30 a.m. to 4:00 p.m. Eastern Time, Monday through Friday, and exchanges close on weekends and market holidays. Outside those hours, most beginners simply wait until the market reopens.

Here is a key point that surprises many newcomers. When you buy a share, you usually are not buying it from the company. A company sells its shares once, and after that those shares trade among investors on the **secondary market**. So if you buy one share for $50, you are buying it from another investor who is selling, and the exchange matches the two of you at that price.

To actually place a trade you need a middleman, which is covered in [[Brokers and Brokerage Accounts]]. To understand the prices you see quoted, see [[The Bid, the Ask, and the Spread]].

## Going deeper

### Analogy: an auction house that never closes its catalogue

An exchange is like an auction house where thousands of auctions run at once,
continuously, all day. Instead of an auctioneer shouting, a computer keeps a
list of everyone's offers (the **order book**) and instantly matches a buyer and
a seller whenever their prices meet.

### How a price actually forms

Suppose these orders are waiting for one stock:

```text
Buyers (bids)            Sellers (asks)
 200 shares @ $49.98      100 shares @ $50.02
 300 shares @ $49.95      400 shares @ $50.05
```

Nobody trades — the best buyer wants \$49.98, the best seller wants \$50.02. Then
someone sends "buy 100 now": it matches the seller at **\$50.02**, and the "last
price" you see on the quote becomes \$50.02. Every price you see is simply the
most recent such match.

### Why the market "goes up"

"The market rose 1%" means an index (a basket of stocks) rose 1%: on balance,
buyers were more eager than sellers, so trades happened at higher prices.
Nobody "decides" the price — it emerges from millions of these matches.

### Common misconceptions

* *"There's a fixed amount of money in the market."* Prices can fall without money
  "leaving": if the next trade happens at a lower price, everyone's holdings are
  marked lower.
* *"For every buyer there's a seller, so prices can't move."* Every trade has both
  — but *at what price* they agree is what moves.

**Try it:** *Practice — An Order Book Simulator* builds this matching yourself.
