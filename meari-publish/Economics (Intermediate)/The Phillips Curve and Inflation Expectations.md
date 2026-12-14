---
created: "2026-06-16"
id: the-phillips-curve-and-inflation-expectations
source: meari-course
study:
  answer: 'The Phillips curve began as an empirical claim: lower unemployment came paired with higher inflation, suggesting policymakers could "buy" jobs with a bit more inflation. The 1970s shattered this. Oil shocks and loose policy produced stagflation — roughly 9% inflation alongside 8%+ unemployment — a combination the simple curve said was impossible. Friedman and Phelps explained why: the trade-off only works while inflation surprises people. Once workers and firms expect inflation, they bake it into wages and prices, shifting the curve up. So there is no permanent trade-off; in the long run unemployment returns to its natural rate regardless of inflation. The modern "expectations-augmented" curve makes inflation depend on expected inflation plus the gap between actual and natural unemployment. This is why credible, independent central banks obsess over "anchoring" expectations. It also frames today''s soft-landing debate: can a central bank cool inflation from a peak back toward 2% without driving unemployment sharply up? That hinges on whether expectations stayed anchored — if they did, disinflation can be relatively painless; if not, it requires a costly recession to re-anchor them.'
  kind: essay
  prompt: Why did the simple Phillips curve break down in the 1970s, and how does the expectations-augmented version explain both stagflation and the modern debate over whether a "soft landing" is possible?
subject: Economics (Intermediate)
title: The Phillips Curve and Inflation Expectations
---

## Quick Summary
The Phillips curve began as an empirical claim: lower unemployment came paired with higher inflation, suggesting policymakers could "buy" jobs with a bit more inflation. The 1970s shattered this. Oil shocks and loose policy produced stagflation — roughly 9% inflation alongside 8%+ unemployment — a combination the simple curve said was impossible.

In 1958, economist A.W. Phillips plotted nearly a century of British data and found a striking pattern: when **unemployment** was low, **wage inflation** tended to be high, and vice versa. Economists quickly reinterpreted this as a relationship between price inflation and unemployment — the **Phillips curve**. The policy implication was seductive. If the relationship was stable, governments faced a menu: accept, say, 6% unemployment with 2% inflation, or push unemployment down to 4% by tolerating 5% inflation. Stimulate the economy, and you slide along the curve toward more jobs and more inflation.

For the 1960s, the curve seemed to hold. Then the 1970s blew it apart. The United States experienced **stagflation** — simultaneously high inflation and high unemployment. In 1975, U.S. inflation ran around 9% while unemployment hit 8.5%. By 1980, inflation exceeded 13%. The simple curve, which said these variables move in opposite directions, was useless: the data points were scattering up and to the right, not tracing a clean downward slope.

The explanation came from Milton Friedman and Edmund Phelps, who argued *before* the breakdown that the trade-off was an illusion built on **inflation surprises**. Suppose the central bank prints money to push unemployment below its sustainable level. Prices rise, and because workers initially expect old, lower inflation, their real wages fall, so firms hire more. But workers aren't fooled forever. Once they *expect* 5% inflation, they demand 5% higher wages just to stand still. Real wages return to normal, the extra hiring evaporates, and unemployment drifts back — now with permanently higher inflation. The economy returns to what they called the **natural rate of unemployment** (today often labeled NAIRU, the non-accelerating-inflation rate of unemployment).

This logic produces the **expectations-augmented Phillips curve**. In stylized form:

- **Inflation = Expected inflation − b × (Unemployment − Natural rate)**

Three features follow:

- There is **no permanent trade-off**. In the long run, unemployment sits at its natural rate regardless of the inflation rate; the long-run Phillips curve is vertical.
- A short-run trade-off still exists, but *only* to the extent policy creates a gap between actual and expected inflation.
- **Expectations** are the pivot. If people raise their expected inflation, the entire short-run curve shifts upward — exactly what the inflation-fueled, mistrustful 1970s delivered.

This is why modern central banks treat **anchoring expectations** as their core job, and why **central-bank independence** matters: a bank credibly committed to, say, 2% can keep expected inflation near 2% even when energy prices spike, limiting the damage. Paul Volcker's early-1980s campaign showed the flip side — re-anchoring un-anchored expectations required pushing unemployment to nearly 11% in a deliberate recession. The pain was the point: only a visible, costly commitment convinced people inflation would actually fall.

The framework directly illuminates today's **soft landing** debate, which you'll see threaded through every central-bank story in the news. After the 2021–2023 inflation surge, the question was whether inflation could fall from its peak back toward 2% *without* a sharp rise in unemployment. The Phillips curve gives the answer's structure: if long-run expectations stayed anchored near 2% — because the public still trusted the central bank — then much of the high inflation was a temporary supply-and-demand bulge that could deflate with only modest labor-market cooling. If expectations had drifted up, disinflation would instead require a recession to break them. So when you read that "inflation expectations remain well anchored," recognize it as the single most important sentence: it is the difference between a soft landing and a hard one. This whole story is the dynamic flip side of the [[Aggregate Demand and Aggregate Supply]] model, where the same demand and supply shocks show up as shifts in output and the price level.

## Going deeper

### Analogy: wages chasing prices

If workers expect 2% inflation, they ask for 2% raises. Push unemployment very
low and they ask for more. Once they've seen prices rise faster, they expect
more next year too, and the chase speeds up.

### Worked example: the expectations-augmented curve

```text
inflation = expected inflation − β × (unemployment − natural rate)
```

With β = 0.5, a natural rate of 4.5% and expected inflation of 2%, holding
unemployment at **3.5%** gives:

| Year | Expected | Actual inflation |
|---|---|---|
| 1 | 2.0% | 2.5% |
| 2 | 2.5% (adaptive) | 3.0% |
| 3 | 3.0% | 3.5% |

Inflation keeps **accelerating** as long as unemployment stays below its
natural rate. There is no permanent trade-off. You'll simulate this, then show
that **anchored** expectations (people keep expecting 2%) keep inflation
stable. That is why central banks guard their credibility so carefully.

### The 1970s lesson

Policymakers tried to buy low unemployment with a little more inflation.
Expectations adjusted, and they got **stagflation**: high inflation **and**
high unemployment.
