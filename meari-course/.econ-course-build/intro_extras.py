"""'Going deeper' sections for Introduction to Economics, keyed by lesson file stem."""

EXTRAS = {

"Scarcity and the Economic Problem": r"""
## Going deeper

### Analogy: your phone's storage

Your phone has 128 GB. Photos, apps and music all want space, so every new app
means fewer photos. Nobody is being unfair. The space is simply **limited
relative to what you want**. Economies face the same thing with workers,
land, machines and time.

### Scarcity is not a shortage

| | Scarcity | Shortage |
|---|---|---|
| What it is | Wants exceed resources, always and everywhere | Quantity demanded exceeds quantity supplied **at the current price** |
| Goes away? | Never | Yes: when the price rises or supply grows |
| Example | Not enough time to do everything | Concert tickets sold out at \$50 |

### Worked example: a 24-hour budget

You have 24 hours: 8 for sleep, 9 for work and commuting, which leaves 7. If
you add a 2-hour gym session, only 5 hours remain for everything else. Every
"yes" quietly says "no" to something. That is the economic problem in
miniature, and the next lesson gives the "no" a name: **opportunity cost**.

### The three questions in one news story

"Government funds a new chip factory." **What** is produced? More chips, and
fewer of whatever those engineers and that money would have made. **How**?
Highly automated lines. **For whom**? Chipmakers' customers and workers, partly
paid for by taxpayers.
""",

"Opportunity Cost and Trade-offs": r"""
## Going deeper

### Analogy: a playlist with a fixed length

A 60-minute playlist can hold one more song only if another comes out. The cost
of adding a song is **the song you remove**, not the price of the track.

### Worked example: increasing opportunity cost

A country's production possibilities frontier (PPF):

| Point | Cars | Wheat (tons) |
|---|---|---|
| A | 0 | 100 |
| B | 20 | 90 |
| C | 40 | 60 |
| D | 50 | 0 |

* A→B: 20 more cars cost 10 wheat, so **0.5 wheat per car**.
* B→C: 20 more cars cost 30 wheat, so **1.5 wheat per car**.
* C→D: 10 more cars cost 60 wheat, so **6 wheat per car**.

Each extra car costs more wheat, because the last workers and fields moved
into car-making are the ones least suited to it. That is why the frontier
**bows outward**.

### Sunk costs: what's spent is spent

You paid \$80 for a concert ticket and feel sick on the night. The \$80 is gone
whether you go or not, so it should not count. Only the comparison that still
matters counts: an evening feeling ill at the concert versus resting at home.
In the exercise you'll write a decision function that ignores sunk costs
explicitly.
""",

"Marginal Thinking and Incentives": r"""
## Going deeper

### Analogy: one more slice

Nobody decides "should I eat pizza at all?" at slice four. You decide "is
**one more** slice worth it?" That is marginal thinking: compare the
**extra** benefit with the **extra** cost of the next unit.

### Worked example: stop where MB < MC

Slices cost \$5 each. Your marginal benefit (what each extra slice is worth to
you) is 10, 7, 4, 2.

| Slice | MB | MC | Buy? |
|---|---|---|---|
| 1 | 10 | 5 | yes |
| 2 | 7 | 5 | yes |
| 3 | 4 | 5 | **no**: stop here |

You buy 2 slices. Your total net benefit is (10 − 5) + (7 − 5) = **7**. A third
slice would lower it to 6.

### Average vs marginal: the airline seat

A flight costs \$20,000 to run with 100 seats, so the **average** cost is \$200 a
seat. But one empty seat an hour before take-off costs almost nothing extra to
fill: perhaps \$20 for a snack and a little fuel. Selling it for \$60 is
profitable, even though \$60 < \$200. Decisions about "one more" use marginal
cost, not average cost.

### Incentives change behaviour, and not always as planned

A tax raises the marginal cost of an activity, and a subsidy lowers it. People
respond at the margin. That is why badly designed incentives backfire, as in
the cobra effect in this lesson.
""",

"Demand": r"""
## Going deeper

### Analogy: a crowd at a market stall

Drop the price and more people stop at the stall: that is a **movement along**
the demand curve. If a heatwave hits and everyone wants ice cream at *every*
price, the whole crowd grows: that is a **shift** of the curve.

### A demand curve as an equation

A simple linear demand curve: **Qd = 100 − 2P**.

| Price | Quantity demanded |
|---|---|
| \$10 | 80 |
| \$20 | 60 |
| \$30 | 40 |

If incomes rise and the curve becomes **Qd = 120 − 2P**, people buy 20 more at
*every* price. The curve has shifted right.

### Movement vs shift, at a glance

| Change | Effect on the demand curve |
|---|---|
| The good's own price | Movement **along** it |
| Income, tastes, prices of substitutes or complements, expectations, number of buyers | The whole curve **shifts** |

### Common misconception

"Prices rose, so demand fell." Careful: the higher price lowered the
**quantity demanded** (a movement along the curve). **Demand** itself, the
whole curve, only changes when something other than the price changes.
""",

"Supply": r"""
## Going deeper

### Analogy: farmers deciding what to plant

When strawberries sell high, farmers plant more strawberries: that is a
**movement along** supply. When a new irrigation technique lowers costs, they
grow more **at every price**: that is a **shift**.

### A supply curve as an equation

**Qs = −20 + 3P**. (Below about \$6.67 nobody supplies anything, because the
price doesn't cover costs.)

| Price | Quantity supplied |
|---|---|
| \$10 | 10 |
| \$20 | 40 |
| \$30 | 70 |

A cost increase, such as dearer fertiliser, might change it to **Qs = −35 + 3P**:
15 fewer units at every price, so the curve shifts **left**.

### What shifts supply

* input prices (wages, energy, materials)
* technology
* the number of sellers
* expectations about future prices
* taxes and subsidies on producers
* weather and disasters, for farm goods

### Common misconception

"Higher prices make suppliers produce more, so supply rose." No: the quantity
supplied rose. **Supply** (the curve) only rises when something other than the
good's own price makes producing cheaper or more attractive.
""",

"Market Equilibrium": r"""
## Going deeper

### Analogy: a tug of war that settles

Buyers pull the price down and sellers pull it up. The rope stops where the
two pulls balance: **quantity demanded = quantity supplied**.

### Solving for equilibrium

Using the last two lessons' curves:

```text
100 − 2P = −20 + 3P   →   120 = 5P   →   P* = 24,   Q* = 52
```

### What happens away from equilibrium

| Price | Qd | Qs | Situation | Pressure |
|---|---|---|---|---|
| \$20 | 60 | 40 | **shortage** of 20 | price rises |
| \$24 | 52 | 52 | equilibrium | none |
| \$30 | 40 | 70 | **surplus** of 30 | price falls |

The exercise simulates this: start at any price and nudge it in proportion to
the shortage or surplus. It converges to \$24.

### A shift, step by step

Demand rises to **Qd = 120 − 2P**: 120 − 2P = −20 + 3P, so P = 28 and Q = 64.
Price and quantity **both rise**. The general rules are:

| Shock | Price | Quantity |
|---|---|---|
| Demand ↑ | ↑ | ↑ |
| Demand ↓ | ↓ | ↓ |
| Supply ↑ | ↓ | ↑ |
| Supply ↓ | ↑ | ↓ |
""",

"Elasticity of Demand and Supply": r"""
## Going deeper

### Analogy: how stretchy a rubber band is

Pull on demand with a price change. If quantity stretches a lot, demand is
**elastic**. If it barely moves, demand is **inelastic**. Insulin is barely
stretchy at all; one brand of cola among many is very stretchy.

### The midpoint formula

Using averages makes the answer the same whether the price goes up or down:

```text
%ΔQ = (Q2 − Q1) / ((Q1 + Q2)/2)
%ΔP = (P2 − P1) / ((P1 + P2)/2)
elasticity = %ΔQ / %ΔP
```

**Worked example.** The price rises from \$10 to \$12 and quantity falls from 100
to 80.

* %ΔQ = −20 / 90 = −22.2%
* %ΔP = 2 / 11 = 18.2%
* elasticity ≈ **−1.22**. Its size is above 1, so demand is **elastic**.

### The total revenue test

Revenue was 10 × 100 = \$1,000 and became 12 × 80 = **\$960**. For elastic
demand, a price rise **lowers** revenue. For inelastic demand (size below 1),
a price rise **raises** revenue. That is why governments tax tobacco and fuel:
demand is inelastic, so the tax raises a lot of money.

| \|elasticity\| | Name | Price ↑ → revenue |
|---|---|---|
| > 1 | elastic | falls |
| = 1 | unit elastic | unchanged |
| < 1 | inelastic | rises |
""",

"Costs, Production, and Profit": r"""
## Going deeper

### Analogy: a food truck

The truck's lease is a **fixed cost**: you pay it even if you sell nothing.
Ingredients are a **variable cost**: they rise with every burger. The
**marginal cost** is what the *next* burger adds.

### Worked example: a cost table

Fixed cost is \$100.

| Q | Variable cost | Total cost | Marginal cost | Average total cost |
|---|---|---|---|---|
| 0 | 0 | 100 | – | – |
| 1 | 30 | 130 | 30 | 130 |
| 2 | 50 | 150 | 20 | 75 |
| 3 | 80 | 180 | 30 | 60 |
| 4 | 120 | 220 | 40 | 55 |
| 5 | 180 | 280 | 60 | 56 |

### Choosing output: produce while price ≥ MC

At a market price of **\$45**, units 1 to 4 each add at least as much revenue
as they cost (MC of 30, 20, 30 and 40 are all ≤ 45). The 5th would cost 60,
so stop at **Q = 4**.

* Revenue: 4 × 45 = 180. Total cost: 220. **Loss: −\$40.**
* Shutting down instead would lose the whole fixed cost: **−\$100**.

Producing at a loss is better here, because revenue (180) covers the variable
cost (120) and contributes to the rent. The short-run **shutdown rule** is to
close only if revenue can't cover variable costs.

### Accounting vs economic profit

If the owner could earn \$50,000 elsewhere, that forgone salary is an
**implicit cost**. A business showing \$40,000 of accounting profit then has an
economic profit of **−\$10,000**: the owner would be better off employed.
""",

"Perfect Competition and Monopoly": r"""
## Going deeper

### Analogy: a farmers' market vs the only shop on an island

At a busy farmers' market, nobody can charge more than the next stall: they
are **price-takers**. The only shop on an island can raise prices and still
sell, just less: it is a **price-maker**.

### Worked example: same market, two structures

Demand is **P = 100 − Q** and marginal cost is constant at **\$20**.

**Perfect competition:** price falls to marginal cost, so P = 20 and Q = 80.

**Monopoly:** the firm sets marginal revenue equal to marginal cost. With linear
demand, MR = 100 − 2Q.

```text
100 − 2Q = 20  →  Q = 40,  P = 100 − 40 = 60
```

| | Competition | Monopoly |
|---|---|---|
| Price | \$20 | \$60 |
| Quantity | 80 | 40 |
| Consumer surplus | ½ × 80 × 80 = **3,200** | ½ × 40 × 40 = **800** |
| Producer profit | 0 | (60 − 20) × 40 = **1,600** |
| Deadweight loss | 0 | ½ × 40 × 40 = **800** |

The monopoly turns 1,600 of the consumers' surplus into profit. The other 800
simply **vanishes**: trades worth more than they cost never happen. That
vanished value is the deadweight loss.

### Why MR is below the price

To sell one more unit, the monopolist must cut the price on **every** unit,
not just the last one. So the extra revenue from the next unit is less than
its price.
""",

"Measuring the Economy with GDP": r"""
## Going deeper

### Analogy: a shop's till receipt

GDP is the country's till receipt for one period: everything **final** sold,
added up once. Flour sold to a bakery doesn't count separately, because it is
already inside the price of the bread.

### Worked example: the expenditure approach

| Component | \$ billion |
|---|---|
| Consumption C | 700 |
| Investment I | 200 |
| Government G | 250 |
| Exports X | 150 |
| Imports M | 200 |

GDP = 700 + 200 + 250 + (150 − 200) = **1,100**.

Imports are subtracted because they were already counted inside C, I and G,
but they weren't produced at home.

### Nominal vs real growth

Nominal GDP grows 6% while prices rise 4%. Real growth is:

```text
(1.06 / 1.04) − 1 = 1.92%   (approximately 6% − 4% = 2%)
```

Headlines nearly always quote **real** growth, because nominal growth can come
purely from prices.

### Per person

GDP of 1,100 billion and 50 million people gives GDP per capita = **\$22,000**.
If GDP grows 2% but population grows 1%, the average person is only about 1%
better off.
""",

"Inflation and Unemployment": r"""
## Going deeper

### Analogy: a shrinking ruler

Inflation is a ruler that shrinks every year. Your salary still says
"3,000,000" but measures less stuff. Unemployment is the economy's empty
seats: people who want to work and can't find a place.

### Worked example: a price index

A basket of 10 lunches and 4 bus passes:

| Item | Year 1 price | Year 2 price |
|---|---|---|
| Lunch (×10) | \$8 | \$8.50 |
| Bus pass (×4) | \$30 | \$30 |
| **Basket cost** | **\$200** | **\$205** |

Inflation = 205 / 200 − 1 = **2.5%**. A real CPI does the same with hundreds of
items, weighted by how households actually spend.

### Worked example: the unemployment rate

```text
unemployment rate = unemployed / labour force
labour force      = employed + unemployed (actively looking)
```

94 million employed and 6 million unemployed: 6 / 100 = **6%**. If 1 million
unemployed people give up looking, they leave the labour force: 5 / 99 =
**5.05%**. The rate **falls** even though nobody found a job. That is why
analysts also watch the **participation rate**.

### How fast inflation erodes savings

The **rule of 70**: at 7% inflation, prices double in about 70 / 7 = 10 years,
so cash loses half its purchasing power in a decade.
""",

"Money and Monetary Policy": r"""
## Going deeper

### Analogy: a thermostat

The central bank watches the "temperature" (inflation and jobs) and adjusts
the heating (interest rates). Too hot: raise rates to cool spending. Too
cold: cut rates to warm it up. The building responds slowly, so a good
thermostat acts early and avoids overreacting.

### Real vs nominal interest rates

```text
real rate ≈ nominal rate − inflation       (exactly: (1+i)/(1+π) − 1)
```

A 5% savings rate with 3% inflation gives a real return of about **2%**
(exactly 1.94%). With 6% inflation it would be **−3%**: you lose purchasing
power even while "earning" interest. Real rates are what change behaviour.

### How a rate change spreads

```text
policy rate ↑
  → bank loan and mortgage rates ↑   → borrowing and spending ↓
  → bond yields ↑, stock values ↓    → wealth effect, spending ↓
  → currency ↑ (higher returns attract money) → exports ↓, imports cheaper
  → demand cools → inflation ↓ (with a lag of a year or more)
```

### The three jobs of money, tested

If shops start quoting prices in dollars instead of the local currency, money
has failed as a **unit of account**. If people rush to spend wages the same
day, it is failing as a **store of value**. Both are classic signs of very
high inflation.
""",

"Fiscal Policy and Government Budgets": r"""
## Going deeper

### Analogy: ripples in a pond

A government spends \$10 billion on a bridge. Workers spend part of their
wages at shops, shop owners spend part of that, and so on. Each ripple is
smaller than the last, but together they add up to more than the first splash.

### The spending multiplier

If people spend a fraction **MPC** (marginal propensity to consume) of each
extra dollar:

```text
total effect = ΔG × (1 + MPC + MPC² + …) = ΔG × 1 / (1 − MPC)
```

With MPC = 0.8 the multiplier is 5, and the rounds go 10, 8, 6.4, 5.12, …,
adding up to **50**. Real-world multipliers are much smaller (often estimated
at around 0.5 to 2), because some of each dollar leaks into **taxes, savings and
imports**, and because interest rates may rise in response.

### Deficit vs debt

| | Meaning | Analogy |
|---|---|---|
| **Deficit** | This year's spending minus revenue | This month's overspending on a credit card |
| **Debt** | The sum of all past deficits (minus surpluses) | The card's total balance |

Debt of 1,000 plus a deficit of 50 gives next year's debt of **1,050**. Cutting
the deficit from 50 to 20 still means the debt **grows**, just more slowly.

### Automatic stabilisers

In a recession, tax revenue falls and unemployment benefits rise without any
new law, so the deficit widens on its own and cushions the downturn.
""",

"Market Failures and Externalities": r"""
## Going deeper

### Analogy: a noisy neighbour's party

The party is fun for the guests and costly for you, the sleepless neighbour.
The host only weighs the guests' fun against their own costs, so the party
runs **too long**. Your lost sleep is an **external cost**.

### Worked example: the right size of a tax

Demand is **P = 100 − Q**. Producers' private marginal cost is **\$20**. Each
unit also causes **\$20** of pollution damage, so the social marginal cost is
**\$40**.

* **Market outcome:** 100 − Q = 20 → **Q = 80**.
* **Social optimum:** 100 − Q = 40 → **Q = 60**.
* **Deadweight loss** of the 20 extra units: ½ × 20 × 20 = **\$200**.

A **Pigouvian tax** of \$20 per unit (equal to the external damage) raises the
private cost to \$40, and the market produces exactly 60 by itself.

### Public goods and free riders

| | Rival (my use reduces yours) | Non-rival |
|---|---|---|
| **Excludable** | Private goods (a sandwich) | Club goods (streaming services) |
| **Non-excludable** | Common resources (fish in the sea) | **Public goods** (national defence, street lights) |

Nobody can be stopped from enjoying a public good, so each person hopes
others will pay for it, and markets provide too little. That is the
**free-rider problem**.
""",

"Comparative Advantage and International Trade": r"""
## Going deeper

### Analogy: the lawyer and the typist

A top lawyer types faster than her assistant. She still hires him, because an
hour of her time spent typing is an hour not billed at \$400. She has the
**absolute** advantage in typing, but he has the **comparative** advantage.

### Worked example

Output per worker-hour:

| | Chips | Shirts |
|---|---|---|
| Country A | 6 | 3 |
| Country B | 1 | 2 |

A is better at **both** (absolute advantage). Now compare opportunity costs:

* A: 1 shirt costs 6/3 = **2 chips**.
* B: 1 shirt costs 1/2 = **0.5 chips**.

B gives up less to make shirts, so **B specializes in shirts and A in chips**.
Any trading price between **0.5 and 2 chips per shirt** leaves both countries
better off. At 1 chip per shirt, B swaps a shirt (which cost it 0.5 chips) for
a whole chip, and A gets a shirt for 1 chip instead of 2.

### Why trade still has losers

The country gains on average, but the workers in industries that shrink can
lose. Arguments about trade are often about that **distribution** of gains,
not about whether trade creates them.
""",

"Decoding Central Bank Headlines": r"""
## Going deeper

### Analogy: a weather forecaster's tone

Central bankers choose words as carefully as numbers. "We remain vigilant on
inflation" (hawkish) is like "storms likely". "We will be patient" (dovish) is
like "clear skies ahead". Markets often move more on the **tone** than on the
decision itself.

### Basis points in money

1 basis point = 0.01 percentage point, so 25 bp = 0.25 pp. What does +25 bp
mean for a \$300,000, 30-year mortgage?

```text
monthly payment = L × r / (1 − (1 + r)^−n),   r = annual rate / 12,  n = 360
6.00%  →  $1,798.65 a month
6.25%  →  $1,847.15 a month   (+$48.50 a month, ≈ $17,500 over the loan)
```

You'll write this formula in the exercise.

### Reading the statement

| Phrase | Leans |
|---|---|
| "further tightening may be appropriate" | hawkish |
| "inflation remains elevated" | hawkish |
| "risks are now more balanced" | turning neutral |
| "we will monitor incoming data" | neutral, wait and see |
| "support the recovery", "patient" | dovish |

### Expectations matter

If markets fully expected a 25 bp cut, the cut itself barely moves prices. A
**hold** when a cut was expected can send markets down, because the news was
the **surprise**.
""",

"Making Sense of Inflation and Cost-of-Living Reports": r"""
## Going deeper

### Analogy: a car's speed vs its position

The **price level** is where the car is, and **inflation** is its speed.
"Inflation fell from 5% to 3%" means the car slowed down. It is still moving
forward, so prices are still rising, just more slowly.

### Monthly vs yearly numbers

A headline "prices rose 0.3% last month" annualizes to:

```text
(1.003)^12 − 1 ≈ 3.66% a year
```

A month of 0.5% is about **6.2%** annualized, which is alarming for a central
bank aiming at 2%.

### Worked example: disinflation is not deflation

| Year | Price index | Inflation |
|---|---|---|
| 1 | 100 | – |
| 2 | 105 | 5.0% |
| 3 | 108 | 2.9% |
| 4 | 107 | **−0.9% (deflation)** |

Years 2 to 3 show **disinflation**: prices are still rising, but more slowly.
Only year 4 shows **deflation**.

### Real wages

Wages +4% with inflation 3.1% gives a real wage change of
1.04 / 1.031 − 1 ≈ **+0.87%**. With wages +2% and inflation 3.1%, it is
≈ **−1.07%**: a pay cut in disguise, which is the "cost-of-living squeeze".
""",

"Recessions, Growth, and the Business Cycle in the News": r"""
## Going deeper

### Analogy: a car's dashboard warning lights

**Leading indicators** (orders, permits, the yield curve) are like a fuel
warning light that comes on before the tank is empty. **Lagging indicators**
(unemployment) are like noticing you have stopped. **Coincident** ones (output,
income) show where you are now.

### Annualized vs quarterly growth

The same quarter can make two different headlines:

```text
quarter-on-quarter growth: 0.4%
annualized: (1.004)^4 − 1 ≈ 1.61%
```

The US usually reports the **annualized** figure. Korea, the UK and the euro area
usually report the **quarterly** one. "US grows 2%" and "Korea grows 0.5%" can
describe similar speeds.

### Rules of thumb

* **Technical recession:** two consecutive quarters of negative growth.
* **Sahm rule:** a recession has probably started when the 3-month average
  unemployment rate rises **0.5 percentage points** above its low of the past
  12 months.
* **Yield curve inversion:** the 10-year yield below the 2-year yield (for
  example 4.0% vs 4.5%, a spread of −0.5). It has often come before US
  recessions, with a long and variable lag.

### Common misconception

"Growth slowed, so we're in recession." A slowdown is still growth. A recession
means output is actually falling, broadly and for a while.
""",

"Understanding Markets, Stocks, and Exchange Rates": r"""
## Going deeper

### Analogy: a seesaw between bond prices and yields

A bond pays a fixed coupon. When new bonds start paying more, old bonds must
become **cheaper** to compete. Prices and yields sit on opposite ends of a
seesaw.

### Worked example: bond price and yield

A bond pays \$50 a year forever and costs \$1,000, a 5% yield. If market rates
rise to 6%, a buyer will only pay the price that makes \$50 a 6% return:

```text
price = 50 / 0.06 ≈ $833   (−17%)
```

Longer-dated bonds swing more for the same rate change.

### Exchange rates: two views of one move

The won-dollar rate goes from 1,300 to 1,400 won per dollar.

* The **dollar** strengthened by 1,400 / 1,300 − 1 = **+7.7%**.
* The **won** weakened by 1,300 / 1,400 − 1 = **−7.1%**.

Headlines say "the won fell to 1,400". A **higher** won-per-dollar number means
a **weaker** won.

### Who wins and who loses from a strong dollar

| Good for | Bad for |
|---|---|
| Americans travelling abroad | US exporters |
| Foreign exporters selling to the US | Countries and firms with dollar debts |
| Importers into the US | Emerging-market currencies |
""",

"Korean Stock Market Basics": r"""
## Going deeper

### Analogy: a class photo where a few students are giants

In a market-cap-weighted index, a handful of very large companies fill most of
the picture. When one of them moves, the whole photo seems to move.

### Worked example: concentration

If one company is 25% of the index and rises 8% while everything else is flat:

```text
index change = 0.25 × 8% = +2.0%
```

"KOSPI up 2%" might really mean "one chipmaker up 8%". Always check what drove
the move.

### Worked example: a foreign investor's return

The KOSPI rises 10% in a year, but the won weakens from 1,300 to 1,400 per
dollar. For an investor counting in dollars:

```text
dollar return = 1.10 × (1300 / 1400) − 1 ≈ +2.1%
```

Most of the gain disappears in the currency. This is why foreign flows and the
won tend to move together, and why a weak won can make foreigners sell.

### Reading the market's mood

| Signal | Often suggests |
|---|---|
| KOSPI ↑, KOSDAQ ↓ | Preference for large, stable exporters; little appetite for risk |
| KOSDAQ ↑ strongly | Retail-driven risk appetite (biotech, growth) |
| Foreigners net selling, won ↓ | Global risk-off or rising US rates |
""",

"Reading Korean Market Headlines": r"""
## Going deeper

### Analogy: three connected gears

The **BOK rate**, the **won**, and **exports** are linked gears. Turn one and
the others move: a rate cut can weaken the won, and a weaker won raises
exporters' revenue in won.

### Worked example: an exporter's revenue in won

A company sells \$1 million of chips abroad.

| Exchange rate | Revenue in won |
|---|---|
| 1,300 ₩/\$ | ₩1.30 billion |
| 1,400 ₩/\$ | ₩1.40 billion (+7.7%) |

The same sale is worth more won when the won weakens. That is why "won
weakens, KOSPI rises" can happen, especially for exporters.

### Worked example: rates and household debt

A household has a ₩300 million floating-rate loan. A +0.25 percentage-point
rise costs:

```text
300,000,000 × 0.0025 = ₩750,000 more interest a year (≈ ₩62,500 a month)
```

With high household debt, small rate moves bite many families at once. That
is one reason the BOK moves cautiously.

### The interest-rate gap

If the BOK rate is 3.0% and the US rate 4.5%, the **gap is −1.5 points**.
Dollar assets pay more, which can pull money out of won assets and push the
won down. That gap often appears in headlines about BOK decisions.
""",

"Global Economy Trade, Debt, and Crises in the Headlines": r"""
## Going deeper

### Analogy: a snowball on a hill

Government debt grows by the **interest** on it and shrinks relative to an
economy that **grows**. If the interest rate beats growth, the snowball rolls
uphill unless the government runs surpluses.

### Debt dynamics

With debt-to-GDP ratio d, interest rate r, nominal growth g, and primary
balance p (the surplus before interest, as a share of GDP):

```text
d_next ≈ d × (1 + r) / (1 + g) − p
```

Debt at 100% of GDP, r = 5%, g = 2%, p = 0 gives 100 × 1.05 / 1.02 ≈
**102.9%**, almost 3 points a year with no new spending. If g = 5% and r = 2%,
the ratio **falls** by itself.

### Worked example: foreign-currency debt in a crisis

A country owes \$1 billion. Its currency falls from 10 to 15 per dollar:

```text
cost in local currency: 10 billion → 15 billion (+50%)
```

The debt didn't change; the currency did. This is the classic currency-crisis
trap, and why "debt in its **own** currency" matters so much.

### Tariffs: who really pays?

A 25% tariff turns \$200 of imported steel into \$250 at the border. Importers,
and through them their customers, pay first. How much ends up with foreign
producers depends on elasticities, which the intermediate course covers in
**tax incidence**.
""",
}
