---
created: "2026-06-16"
id: aggregate-demand-and-aggregate-supply
source: meari-course
study:
  answer: 'The AD-AS model plots the overall price level against real output. Aggregate demand slopes down — at lower price levels, real wealth, lower interest rates, and cheaper exports raise total spending. Aggregate supply differs by horizon: short-run aggregate supply (SRAS) slopes up because some prices and wages are sticky, so firms expand output when prices rise; long-run aggregate supply (LRAS) is vertical at potential output, set by labor, capital, and technology, not the price level. Distinguishing demand from supply shocks is the model''s payoff. A positive demand shock (stimulus, a spending boom) raises both output and prices, giving the familiar growth-with-inflation pattern. A supply shock is more troubling: an oil price spike or pandemic shutdown shifts SRAS left, simultaneously pushing prices up and output down. That combination — rising inflation alongside falling output and rising unemployment — is stagflation, which a pure demand-driven model cannot explain. This is why the model is essential for reading the news: it tells you whether an inflation episode is being driven by overheating demand (which tighter policy can cool without much pain) or by a supply constraint (where fighting inflation risks deepening the slump), a genuine policy dilemma.'
  kind: essay
  prompt: How does the AD-AS model distinguish demand shocks from supply shocks, and why does this distinction make stagflation so difficult for policymakers to address?
subject: Economics (Intermediate)
title: Aggregate Demand and Aggregate Supply
---

## Quick Summary
The AD-AS model plots the overall price level against real output. Aggregate demand slopes down — at lower price levels, real wealth, lower interest rates, and cheaper exports raise total spending. Aggregate supply differs by horizon: short-run aggregate supply (SRAS) slopes up because some prices and wages are sticky, so firms expand output when prices rise; long-run aggregate supply (LRAS) is vertical at potential output, set by labor, capital, and technology, not the price level.

In the intro course you met supply and demand for a *single* good. The **AD-AS model** scales that intuition up to the whole economy, and it is the workhorse that economists and journalists reach for when explaining recessions, inflation, and booms. Instead of price and quantity of one product, the axes are the **overall price level** (vertical) and **real GDP** — total output (horizontal). On this diagram we draw **aggregate demand** and **aggregate supply**, and where they meet pins down the economy's price level and output.

**Aggregate demand (AD)** is the total spending in the economy — consumption, investment, government, and net exports — at each price level. It slopes *downward*, but for subtler reasons than a single good. As the price level falls: the real value of people's money holdings rises so they spend more (the **wealth effect**); lower prices tend to lower interest rates, encouraging borrowing and investment (the **interest-rate effect**); and domestic goods become cheaper relative to foreign ones, lifting exports (the **exchange-rate effect**). Anything that boosts spending at a given price level — tax cuts, a confidence surge, stimulus — shifts the whole AD curve right.

**Aggregate supply** is where the model gets its real power, because it behaves differently over different horizons:

- **Short-run aggregate supply (SRAS)** slopes *upward*. In the short run some wages and prices are **sticky** (locked in by contracts and menus), so when the price level rises while costs lag, producing extra output becomes profitable and firms expand. Higher prices, more output.
- **Long-run aggregate supply (LRAS)** is *vertical*, anchored at **potential output** — the economy's full-employment capacity. In the long run, output is determined by real factors (labor force, capital stock, technology, productivity), not by the price level. Printing more money or pumping up demand cannot permanently lift output beyond potential; it only raises prices. This is the bridge to [[Economic Growth and Productivity]], which is about pushing LRAS itself to the right.

The reason to learn this machinery is that it cleanly separates two kinds of disturbance that *look* different in the headlines and *call for opposite policy responses*.

A **demand shock** moves the AD curve. Suppose a wave of stimulus and pent-up spending shifts AD right. Output rises *and* the price level rises — growth comes packaged with inflation. A negative demand shock (a credit crunch, a collapse in confidence) does the reverse: output and prices both fall, the textbook face of a demand-driven **recession**. Crucially, demand-driven inflation and demand-driven slumps move output and prices in the *same* direction.

A **supply shock** moves the SRAS curve, and here the two variables move in *opposite* directions. Picture a sudden tripling of oil prices, or a pandemic that shutters factories and snarls supply chains. Production costs jump, SRAS shifts *left*, and the result is the nightmare combination: **prices rise while output falls and unemployment climbs**. Concretely, the 1973 oil embargo and the 2020-2022 pandemic both delivered this pattern — shortages and price spikes alongside falling real output.

That opposite-direction movement is exactly why **stagflation** — stagnation plus inflation — baffled economists who only had demand-side models. A pure demand framework predicts that high inflation and high unemployment shouldn't coexist; AD-AS shows precisely how a leftward SRAS shift produces both at once. (The same puzzle reshaped how we think about [[The Phillips Curve and Inflation Expectations]].)

For **news literacy**, the model gives you one decisive question whenever inflation flares: *is this demand-pull or cost-push?* If prices are rising because demand is running hot above potential, a central bank can cool things by tightening — painful, but the inflation and the overheating are the same problem. But if prices are rising because of a *supply* constraint, the policymaker faces a genuine dilemma: tightening to fight inflation pushes a contracting economy even further down, while easing to support output pours fuel on prices. When you read "the central bank is in a bind" or "policymakers face an unwelcome trade-off," that is almost always an AD-AS story about a supply shock — and recognizing which curve moved tells you what to expect next.

## Going deeper

### Analogy: a whole-economy market

AD-AS is supply and demand for **everything at once**. The "price" is the
overall price level and the "quantity" is real GDP. The same rule applies:
find what shifted.

### Worked example: an oil shock

AD: **Y = 1200 − 20P**. Short-run AS: **Y = 400 + 20P**. Potential output (LRAS)
is **800**.

```text
before:  1200 − 20P = 400 + 20P  →  P = 20,   Y = 800   (at potential)
oil shock, SRAS: Y = 300 + 20P   →  P = 22.5, Y = 750
output gap = 750 / 800 − 1 = −6.25%
```

Prices **up** and output **down** at the same time is stagflation, a supply
shock.

### Diagnosing a shock from two numbers

| Prices | Output | Likely cause |
|---|---|---|
| ↑ | ↑ | demand shock ↑ |
| ↓ | ↓ | demand shock ↓ |
| ↑ | ↓ | supply shock ↓ (stagflation) |
| ↓ | ↑ | supply shock ↑ (productivity boom, cheap energy) |

A central bank faces a dilemma in a supply shock: fighting inflation deepens
the slump, and supporting output feeds inflation.
