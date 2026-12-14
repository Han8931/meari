---
created: "2026-06-16"
id: interest-rates-and-the-is-lm-intuition
source: meari-course
study:
  answer: 'Interest rates are the price that links saving, investment, and output. The IS-LM framework captures this with two relationships. The IS curve describes the goods market: a lower interest rate makes borrowing cheaper, so firms invest more and households spend more, raising output — hence IS slopes downward in interest-rate/output space. The LM curve describes the money market: for a given money supply, higher output means more transactions and greater money demand, which pushes the interest rate up — so LM slopes upward. Their intersection pins down the interest rate and output that clear both markets simultaneously. The intuition matters because it shows how a central-bank rate move ripples outward. Cutting rates shifts the cost of credit, stimulating interest-sensitive spending like housing, cars, and business investment; raising rates does the reverse, cooling demand to fight inflation. These changes feed straight into aggregate demand. IS-LM is a simplification — it holds the price level fixed and assumes the central bank can steer rates — but it provides the core mental model for why a single policy-rate decision can move mortgages, hiring, currencies, and growth across the whole economy.'
  kind: essay
  prompt: Explain the intuition behind the IS and LM curves and use it to trace how a central bank's decision to cut interest rates affects investment, output, and aggregate demand.
subject: Economics (Intermediate)
title: Interest Rates and the IS-LM Intuition
---

## Quick Summary
Interest rates are the price that links saving, investment, and output. The IS-LM framework captures this with two relationships. The IS curve describes the goods market: a lower interest rate makes borrowing cheaper, so firms invest more and households spend more, raising output — hence IS slopes downward in interest-rate/output space.

Few sentences move markets like "the central bank cut rates by a quarter point." But *why* should one interest rate, set by a committee, ripple out to mortgages, hiring, stock prices, and the value of the currency? The **IS-LM** framework is the classic answer. It is a deliberately stripped-down model — we will keep the math light and focus on the **intuition** — that ties together three things you already half-understand: **saving**, **investment**, and **output**. The key character throughout is the **interest rate**, which you should think of as *the price of borrowing money*, or equivalently *the reward for saving it*.

Start with the **goods market**, captured by the **IS curve** (IS stands for "investment = saving"). The core idea is that the interest rate governs how much borrowing-driven spending happens:

- When interest rates are **low**, loans are cheap. Firms borrow to build factories and buy equipment (**investment** rises); households borrow for houses and cars (**consumption** rises). More spending means higher **output** (GDP).
- When interest rates are **high**, borrowing is expensive, investment and big-ticket spending shrink, and output falls.

So there is an inverse relationship between the interest rate and output: lower rates → more spending → more output. Plotted with the interest rate on the vertical axis and output on the horizontal, the **IS curve slopes downward**. Concretely, if a business project earns a 6% return, it is worth financing when borrowing costs 4% but not when it costs 8% — so as rates fall, more projects clear the bar and investment climbs.

Now the **money market**, captured by the **LM curve** (LM stands for "liquidity = money"). People hold money to make transactions, and the more economic activity there is, the more money they need on hand:

- When **output is high**, there are more transactions, so the **demand for money** is high. With the money supply fixed by the central bank, that greater demand bids up the **interest rate**.
- When output is low, money demand is slack and rates ease.

So in the money market, higher output goes with higher interest rates: the **LM curve slopes upward**. Where the IS and LM curves cross is the single combination of interest rate and output at which *both* the goods market and the money market are in balance at the same time — the economy's short-run resting point.

Here is the payoff. When a **central bank** changes policy, it effectively shifts the LM curve by changing how much money or liquidity is available, steering the interest rate to where it wants it. Trace a **rate cut**:

1. Easier policy pushes the interest rate **down**.
2. Cheaper credit revives interest-sensitive spending — **housing, autos, and business investment** lead the way.
3. That extra spending raises **output** and employment.

A **rate hike** runs the film backward: dearer credit cools investment and big-ticket consumption, slowing the economy — which is exactly the lever a central bank pulls to fight inflation. This is why a single committee decision fans out across the whole economy, and why markets parse every word of the announcement.

Critically, IS-LM is the engine sitting *behind* the demand side of the bigger picture. When rates fall and interest-sensitive spending rises, that *is* a rightward shift in **aggregate demand** — so the rate channel feeds directly into the [[Aggregate Demand and Aggregate Supply]] model you have already seen. IS-LM zooms in on *how* monetary policy moves AD; AD-AS shows what that does to prices and output. The actual instruments a central bank uses to set and transmit rates — the policy rate, reserves, open-market operations — are the subject of [[The Tools of Modern Monetary Policy]].

A few honest caveats keep you from over-reading the model. IS-LM **holds the price level fixed**, so it is best for the short run; over longer horizons you need AD-AS and the supply side. It assumes the central bank can reliably steer rates, which gets harder near the **zero lower bound** when rates are already near zero. And it abstracts from expectations and global capital flows that, in reality, also move rates. Still, for everyday **news literacy** it is hard to beat: when you read that a rate decision is expected to "boost investment," "cool the housing market," or "support growth," you are reading IS-LM intuition. The single most useful habit is to follow the chain — *rate move → cost of borrowing → interest-sensitive spending → output → aggregate demand* — and you will understand most of what a rate headline is really claiming.

## Going deeper

### Analogy: two dials that must agree

The **IS** dial says "at this interest rate, spending supports this much
output". The **LM** dial says "at this output, money demand requires this
interest rate". The economy settles where both dials point to the same spot.

### Worked example

IS: **Y = 1000 − 50r** (higher rates mean less investment). LM: **r = −2 + 0.005Y**
(more output means more money demand and a higher rate).

```text
Y = 1000 − 50(−2 + 0.005Y)  →  1.25Y = 1100  →  Y = 880,  r = 2.4%
```

### Fiscal expansion and crowding out

The government spends more and IS shifts to **Y = 1100 − 50r**:

```text
1.25Y = 1200  →  Y = 960,  r = 2.8%
```

IS shifted right by 100, but output rose only **80**. The higher rate (2.4% →
2.8%) **crowded out** some private investment. If the central bank holds the
rate fixed instead, by expanding money and shifting LM, output rises the full
100. That is why fiscal and monetary policy work best together.
