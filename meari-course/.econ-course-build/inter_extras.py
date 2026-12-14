"""'Going deeper' sections for Economics (Intermediate), keyed by lesson file stem."""

EXTRAS = {

"Utility, Indifference Curves, and Consumer Choice": r"""
## Going deeper

### Analogy: splitting a gift card

You have a \$100 card for coffee and books. The best split is reached when the
**last dollar** spent on coffee brings as much happiness as the last dollar
spent on books. If books gave more per dollar, you'd move a dollar from coffee
to books, until the two are equal.

### Worked example: a Cobb-Douglas consumer

Utility **U = x^0.5 · y^0.5**, income \$100, price of x \$2, price of y \$5.
For this utility function the consumer spends a fixed share of income on each
good (here half each):

```text
x* = 0.5 × 100 / 2 = 25        y* = 0.5 × 100 / 5 = 10
```

Check the **equal marginal utility per dollar** condition:

```text
MUx / Px = 0.5 × √(y/x) / 2 = 0.5 × √0.4 / 2 ≈ 0.158
MUy / Py = 0.5 × √(x/y) / 5 = 0.5 × √2.5 / 5 ≈ 0.158   ✓
```

At this point the indifference curve is **tangent** to the budget line:
MRS = Px / Py = 0.4.

### Income and substitution effects

If the price of x doubles to \$4, then x* = 12.5. Part of that fall is the
**substitution effect** (x is now relatively dearer than y). Part is the
**income effect** (the same \$100 buys less overall). For an inferior good the
income effect pushes the other way.
""",

"Consumer and Producer Surplus": r"""
## Going deeper

### Analogy: a bargain and a good sale

You'd have paid \$30 for a concert ticket and got it for \$20: \$10 of
**consumer surplus**. The seller would have sold for \$12 and received \$20: \$8
of **producer surplus**. The trade created \$18 of value from nothing but a
willing swap.

### Worked example: linear curves

Demand **P = 100 − Q** and supply **P = 20 + Q** meet at Q = 40, P = 60.

```text
consumer surplus = ½ × 40 × (100 − 60) = 800
producer surplus = ½ × 40 × (60 − 20)  = 800
total surplus    = 1,600
```

Each area is a triangle between a curve and the price line.

### Why the equilibrium maximizes total surplus

* Producing **less** than 40 leaves trades undone where a buyer values the good
  more than it costs to make, so surplus is lost.
* Producing **more** than 40 means making units that cost more than anyone
  values them, which destroys surplus.

That is the precise sense in which competitive markets are "efficient". It
says nothing about whether the split between buyers and sellers is fair.
""",

"Price Controls, Taxes, and Deadweight Loss": r"""
## Going deeper

### Analogy: a toll booth on a bridge

A toll splits the price drivers pay from what the bridge owner receives. Some
drivers stop crossing at all. Those lost crossings are the **deadweight loss**:
value that neither drivers, owner nor the government collects.

### Worked example: a \$10 tax

Demand **P = 100 − Q** and supply **P = 20 + Q** (equilibrium Q = 40 at \$60). A
\$10 per-unit tax drives a wedge between the two prices:

```text
100 − Q = 20 + Q + 10   →   Q = 35
buyers pay 65,  sellers keep 55,  tax revenue = 10 × 35 = 350
deadweight loss = ½ × 10 × (40 − 35) = 25
```

The buyers' price rose \$5 and the sellers' price fell \$5. The burden is shared
equally **because the two curves are equally steep**. Make demand steeper (more
inelastic) and buyers bear more.

### Worked example: a price ceiling at \$50

Sellers supply 30, buyers want 50, so there is a **shortage of 20**. Only 30
units trade, so the deadweight loss is ½ × (70 − 50) × (40 − 30) = **100**.
(70 is what buyers would pay for the 30th unit; 50 is what it costs.)

The DWL from a tax rises with the **square** of the tax: doubling the tax to \$20
gives Q = 30 and DWL = ½ × 20 × 10 = 100, four times as much.
""",

"Monopolistic Competition and Oligopoly": r"""
## Going deeper

### Analogy: a few petrol stations at a crossroads

With four stations facing each other, any price cut is copied within the hour.
Each owner must guess the others' reactions. That interdependence is the
heart of **oligopoly**.

### Measuring concentration

```text
HHI = Σ (market share in %)²       (0 to 10,000)
CR4 = combined share of the four largest firms
```

Shares of 40, 30, 20 and 10: HHI = 1,600 + 900 + 400 + 100 = **3,000**. If the two
smallest merge (to 30%), HHI = 1,600 + 900 + 900 = **3,400**, a rise of 400.
The rise always equals 2 × 20 × 10.

Recent US merger guidelines treat markets above about **1,800** as highly
concentrated, and an increase of more than **100** there as a red flag. The
exact thresholds vary by country and have changed over time.

### Why cartels are unstable

Each OPEC member gains by quietly pumping a little more than its quota. If
everyone does it, the price collapses. Collusion is a prisoner's dilemma,
covered in the next lesson.
""",

"Game Theory and Strategic Behavior": r"""
## Going deeper

### Analogy: two cafés on the same street

Both would earn more if neither ran discounts. But whatever the other does,
discounting wins you customers, so both discount and both earn less. That
trap is the **prisoner's dilemma**.

### Worked example: payoffs (row player, column player)

| | Cooperate | Defect |
|---|---|---|
| **Cooperate** | 3, 3 | 0, 5 |
| **Defect** | 5, 0 | 1, 1 |

* If the other cooperates, defecting pays 5 > 3. If the other defects,
  defecting pays 1 > 0. **Defect is a dominant strategy.**
* The **Nash equilibrium** is (Defect, Defect) with 1 each, though (Cooperate,
  Cooperate) would give 3 each.

### Repetition changes everything

Over 10 rounds:

| Match | Totals |
|---|---|
| Tit-for-tat vs Tit-for-tat | 30, 30 |
| Tit-for-tat vs Always-defect | 9, 14 |
| Always-defect vs Always-defect | 10, 10 |

Tit-for-tat never "wins" a single match, but in a tournament of many
strategies it earns a lot, because it does very well with cooperators and loses
little to defectors. You'll run such a tournament in the exercise.
""",

"Labor Markets and Wage Determination": r"""
## Going deeper

### Analogy: hiring for a lemonade stand

Hire a helper only if the extra lemonade they make sells for more than their
wage. That is the whole of labour demand: **marginal revenue product ≥ wage**.

### Worked example

The product sells for \$15. Each extra worker adds 10, 8, 6 and then 4 units.

| Worker | Marginal product | MRP = MP × \$15 | Hire at a \$100 wage? |
|---|---|---|---|
| 1 | 10 | 150 | yes |
| 2 | 8 | 120 | yes |
| 3 | 6 | 90 | **no** |
| 4 | 4 | 60 | no |

The firm hires **2**. If the wage falls to \$80 it hires 3. The MRP column *is*
the firm's labour demand curve.

### Monopsony: one big employer

In a company town, hiring one more worker means raising the wage for **all**
workers. So the marginal cost of labour exceeds the wage, and the firm hires
fewer people at a lower wage than a competitive market would. In that case a
well-set **minimum wage can raise employment**. That is why careful studies of
minimum wages find mixed results.
""",

"Aggregate Demand and Aggregate Supply": r"""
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
""",

"Interest Rates and the IS-LM Intuition": r"""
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
""",

"The Phillips Curve and Inflation Expectations": r"""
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
""",

"Economic Growth and Productivity": r"""
## Going deeper

### Analogy: a factory buying machines

The first machine doubles output. The tenth barely helps, because there aren't
enough workers to use it, and every machine also wears out. Eventually the new
machines bought just replace the worn ones. That point is the **steady state**.

### Worked example: the Solow model

Output per worker **y = k^α** with α = 1/3, a saving rate s and depreciation δ:

```text
k_next = s·k^α + (1 − δ)·k
steady state: s·k^α = δ·k   →   k* = (s/δ)^(1/(1−α))
```

| s | δ | k* | y* |
|---|---|---|---|
| 0.20 | 0.05 | 8.0 | 2.00 |
| 0.30 | 0.05 | 14.7 | 2.45 (+22%) |

Saving more raises the **level** of income but not its long-run **growth
rate**. Sustained growth needs rising **total factor productivity**: better
technology, skills and institutions.

### The rule of 70

At 2% a year, income doubles in about 70 / 2 = **35 years**. At 1%, it takes 70
years. Small differences in growth rates compound into enormous differences
in living standards.

### Growth accounting

output growth ≈ α·(capital growth) + (1 − α)·(labour growth) + **TFP growth**.
TFP is the residual: whatever growth that capital and labour can't explain.
""",

"How Banks Create Money": r"""
## Going deeper

### Analogy: a cloakroom that lends out coats

Customers leave coats (deposits). The attendant knows they won't all return at
once, so he lends some out. The borrowers leave them at another cloakroom,
which lends some again. Many more coat **tickets** now exist than coats.

### Worked example: the textbook multiplier

With a reserve ratio of 10%, a \$1,000 deposit allows lending of \$900, which
becomes a deposit elsewhere and allows \$810 of lending, and so on:

```text
total deposits = 1000 × (1 + 0.9 + 0.9² + …) = 1000 / 0.10 = $10,000
```

If people also hold some of each loan as **cash** (a ratio c of cash to
deposits), the money multiplier becomes (1 + c) / (r + c). With r = 0.10 and
c = 0.20 it is 1.2 / 0.3 = **4**, far smaller.

### The modern view: loans create deposits

In practice, banks don't wait for deposits: making a loan **creates** a new
deposit in the borrower's account. What limits lending is demand for loans,
capital rules, risk and the central bank's interest rate, not a fixed
multiplier. Treat the multiplier as an upper bound, not a mechanism.
""",

"The Tools of Modern Monetary Policy": r"""
## Going deeper

### Analogy: a floor and a ceiling

In a **floor system** the central bank pays interest on banks' reserves. No
bank will lend overnight for less than it can earn risk-free at the central
bank, so that rate acts as a floor for market rates. Moving the floor moves
every rate built on it.

### A rule of thumb: the Taylor rule

```text
policy rate = r* + inflation + 0.5 × (inflation − target) + 0.5 × output gap
```

Take r* = 1%, inflation 4%, a 2% target and an output gap of −1%:

```text
1 + 4 + 0.5 × 2 + 0.5 × (−1) = 5.5%
```

If the actual policy rate is 4.5%, the rule says policy is **loose** by
1 point. Central banks don't follow it mechanically, but analysts use it to
judge whether policy is tight or loose.

### The tool kit at a glance

| Tool | What it moves |
|---|---|
| Policy rate / interest on reserves | Short-term rates |
| Forward guidance | Expected future short rates, and so longer rates |
| QE (buying bonds) | Long-term yields ↓, asset prices ↑ |
| QT (shrinking holdings) | The reverse, slowly |
""",

"Financial Markets, Risk, and Bubbles": r"""
## Going deeper

### Analogy: a ladder on a moving truck

Leverage is standing on a taller ladder: you see further, but a small bump
throws you much harder. Bubbles are when everyone climbs higher because others
are climbing.

### Worked example: leverage

You buy a \$500,000 home with \$100,000 down (5× leverage).

| Price change | Your equity | Return on your money |
|---|---|---|
| +10% | \$150,000 | **+50%** |
| −10% | \$50,000 | **−50%** |
| −20% | \$0 | **−100%** |

### Worked example: a margin call

You buy \$100 of stock with \$50 of your own money and \$50 borrowed. The broker
requires equity of at least **25%** of the position:

```text
(P − 50) / P = 0.25   →   P = 66.67
```

A one-third fall forces a sale. When many investors hit that point together,
the forced selling pushes prices down further and triggers more margin calls.
That spiral is how bubbles burst so suddenly.

### Risk and reward

Investors demand a **risk premium** for bearing systematic risk. A common
measure of reward per unit of risk is the **Sharpe ratio**: (expected return −
risk-free rate) / volatility.
""",

"Exchange Rates and the Balance of Payments": r"""
## Going deeper

### Analogy: the price of a currency is just a price

A currency's exchange rate is the price of that currency, set by supply and
demand like any other. Foreigners wanting Korean chips or bonds demand won.
Koreans buying US stocks supply won.

### Purchasing power parity (PPP)

If a burger costs \$5.50 in the US and ₩5,500 in Korea, the PPP rate is
**1,000 ₩/\$**. With the market rate at 1,350, the won looks **undervalued** by
1000 / 1350 − 1 ≈ **−26%**. PPP is a long-run anchor, and currencies stay away
from it for years.

### Interest parity: why the forward rate differs

```text
forward = spot × (1 + i_KRW) / (1 + i_USD)
```

Spot 1,350, Korean rate 3% and US rate 4.5% give a one-year forward of
≈ **1,330.6**. The higher-yielding currency trades at a forward discount, so
there's no free lunch from simply holding the higher-yielding currency
without a hedge.

### The BOP identity

Current account + capital account + financial account (+ errors) = 0. A country
running a current-account **deficit** must have an equal net financial
**inflow**: someone abroad is lending to it or buying its assets.
""",

"Behavioral Economics and Market Anomalies": r"""
## Going deeper

### Analogy: two selves

Today-you wants cake and tomorrow-you wants to be fit. Present bias is
today-you winning every argument, even though both of you would have agreed
in advance to choose the salad.

### Worked example: loss aversion

A coin flip: win \$150 or lose \$100. The expected value is **+\$25**. With loss
aversion λ ≈ 2 (losses feel twice as strong as gains):

```text
felt value = 0.5 × 150 − 0.5 × 2 × 100 = −25   →  most people refuse
```

### Worked example: a preference reversal

With a "β-δ" discounter (β = 0.7 for anything not today, δ ≈ 1 per day):

| Choice | Value | Picks |
|---|---|---|
| \$100 today vs \$110 tomorrow | 100 vs 0.7 × 110 = 77 | **today** |
| \$100 in 30 days vs \$110 in 31 days | 0.7 × 100 vs 0.7 × 110 | **wait** |

The same one-day delay is unbearable now and trivial later. A standard
(exponential) discounter never reverses like this, so the reversal is the
signature of present bias.

### Nudges

Changing a pension plan's **default** from opt-in to opt-out often raises
enrolment dramatically, without removing any choice.
""",

"Reading Advanced Economic Indicators": r"""
## Going deeper

### Analogy: a doctor reading many tests

No single number gives a diagnosis. A doctor combines temperature, blood tests
and symptoms, weighting each by how reliable and timely it is. That is
**triangulation**.

### How a PMI is calculated

Purchasing managers answer "better, same or worse than last month?"

```text
PMI = % better + 0.5 × % same
```

With 30% better, 50% the same and 20% worse: 30 + 25 = **55**, an expansion
(above 50). It measures how **widespread** improvement is, not how big it is.

### Three ways to quote the same index

For an index of 100.0 a year ago, 102.0 three months ago and 103.0 now:

* year-over-year: 103 / 100 − 1 = **3.0%**
* 3-month change: 103 / 102 − 1 ≈ 0.98%
* 3-month annualized: 1.0098⁴ − 1 ≈ **4.0%**, which shows recent momentum

### Revisions

A first jobs estimate of +150k can be revised to +90k. Treat first prints as
provisional, and watch the **trend** of revisions: repeated downward
revisions often signal a turning point.
""",
}
