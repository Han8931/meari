"""'Going deeper' sections appended to each original lesson of the stocks course.

Keyed by the note's file name (without .md). The build strips any previous
section (everything from its '## Going deeper' heading on) before appending, so it is safe to re-run.
"""


EXTRAS = {

"What a Stock Is and Why Companies Issue Shares": r"""
## Going deeper

### Analogy: a pizza that keeps growing

Cut a pizza into 8 slices and you own 1 — that's 12.5%. Now imagine the pizza
*grows* (the company becomes more valuable): your slice grows with it, even
though you still own exactly one slice. That's why owners get rich when
businesses grow, and why lenders (who just get their loan back plus interest)
don't share in the upside.

### Selling shares vs borrowing

A company that needs \$10 million has two basic options:

| | Borrow (debt) | Sell shares (equity) |
|---|---|---|
| Must repay? | Yes, with interest, on schedule | No |
| Gives up ownership? | No | Yes — new owners share future profits |
| If business struggles | Lenders can force bankruptcy | Shareholders just lose value |

Young companies with uncertain profits often prefer equity: there is no
repayment schedule to miss.

### Worked example: an IPO

A private company has 8 million shares, all owned by its founders. In its IPO it
sells **2 million new shares at \$25**.

* Money raised for the company: 2,000,000 × \$25 = **\$50 million** (primary market).
* Shares outstanding after the IPO: 8 + 2 = **10 million**.
* Founders now own 8/10 = **80%**, new public investors 20%.

The next day you buy 100 of those shares from another investor at \$27 on an
exchange. That is the **secondary market**: the \$2,700 goes to the seller, not
to the company.

### Common misconceptions

* *"Buying a share sends money to the company."* Almost never — only in a
  primary offering such as an IPO.
* *"A share is a bet on the price."* It is ownership of a business; the price is
  just what other people will pay for that ownership today.

**Try it:** the next topic's practice exercise computes ownership after an IPO
and after new shares are issued (*dilution*).
""",

"Shareholders, Ownership, and Dividends": r"""
## Going deeper

### Analogy: a rental flat

Owning a flat pays you two ways: rent every month (**dividends**) and the flat
becoming worth more over time (**price appreciation**). Some owners spend the
rent; others use it to renovate so the flat is worth more later — that's a
company *reinvesting* profits instead of paying dividends.

### The numbers investors actually use

```text
dividend yield   = annual dividend per share / share price
total return     = (sell price − buy price + dividends received) / buy price
```

**Worked example.** You buy 100 shares at \$50. Over one year the company pays
\$0.50 per quarter and the price rises to \$54.

* Dividends: 4 × \$0.50 × 100 = **\$200**
* Price gain: (\$54 − \$50) × 100 = **\$400**
* Total return: (\$400 + \$200) / \$5,000 = **12%**
* Dividend yield at purchase: \$2.00 / \$50 = **4%**

### Dilution: when your slice shrinks

If the company issues **new** shares, the pie is cut into more slices. Owning 1,000
of 1,000,000 shares is 0.1%; after 250,000 new shares are issued it is
1,000 / 1,250,000 = **0.08%**. Your slice is smaller — though if the new money
grows the business enough, each slice can still become more valuable.

### Common misconceptions

* *"A high dividend yield is always good."* A yield jumps when the **price falls**
  — sometimes because the market expects the dividend to be cut.
* *"No dividend means no return."* Growth companies reward owners through
  reinvestment and price appreciation instead.

**Try it:** *Practice — Ownership, Dividends and Dilution*.
""",

"Common vs Preferred Stock": r"""
## Going deeper

### Analogy: a concert queue

Preferred shareholders hold "priority" tickets: they get in first and get a
guaranteed seat (a fixed dividend), but they can't vote on the setlist. Common
shareholders queue behind them and might get nothing if the venue is full — but
if the band becomes a sensation, only the common shareholders' tickets become
valuable collectors' items.

### Worked example: who gets paid first?

A company decides to pay out **\$3 million** this year. It has 100,000 preferred
shares with a \$5 fixed dividend and 1 million common shares.

1. Preferred first: 100,000 × \$5 = **\$500,000**.
2. What's left goes to common: \$3,000,000 − \$500,000 = \$2,500,000, i.e.
   **\$2.50 per common share**.

In a bad year with only \$400,000 to pay out, preferred holders get all of it
(\$4 each, and with *cumulative* preferred the missing \$1 is owed later) and
common holders get **nothing**.

### The trade-off in one table

| | Common | Preferred |
|---|---|---|
| Vote | Usually yes | Usually no |
| Dividend | Variable, can be cut | Fixed, paid first |
| Upside if company booms | Unlimited | Limited |
| In bankruptcy | Last in line | Ahead of common (behind lenders) |

**Try it:** the ownership practice includes a payout "waterfall" function.
""",

"Stock Exchanges and the Market": r"""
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
""",

"Brokers and Brokerage Accounts": r"""
## Going deeper

### Analogy: a travel agent with a licence

Airlines (exchanges) only sell seats through licensed agents (brokers). The agent
holds your booking (your shares) in your name and passes your requests on. A good
agent is cheap, reliable and keeps your documents safe — that's what to look for
in a broker.

### What "zero commission" doesn't mean

You still pay in other, quieter ways:

* the **spread** on every trade (next lesson);
* **fund fees** if you buy funds;
* **interest** if you borrow on margin;
* sometimes currency conversion fees on foreign stocks.

### Worked example: margin cuts both ways

You have \$5,000 and borrow \$5,000 on margin to buy \$10,000 of stock.

| Stock moves | Position | Your equity | Your return |
|---|---|---|---|
| +20% | \$12,000 | \$7,000 | **+40%** |
| −20% | \$8,000 | \$3,000 | **−40%** |
| −50% | \$5,000 | \$0 | **−100%** (wiped out) |

Borrowing **doubled** your gains and your losses — and that's before interest.
Brokers also issue a **margin call** (forcing you to add cash or sell) well
before you reach zero, often at the worst moment.

**Try it:** the compounding practice computes how costs add up over time.
""",

"The Bid, the Ask, and the Spread": r"""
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
""",

"Order Types Market, Limit, and Stop": r"""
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
""",

"What Moves a Stock's Price": r"""
## Going deeper

### Analogy: a weather forecast for a picnic

If everyone already expects rain, an umbrella shop's share price already
"knows" it. The price moves when the forecast **changes** — a surprise sunny day
hurts, a surprise storm helps. Stock prices react to *changes in expectations*,
not to whether news is "good" in absolute terms.

### Worked example: good news, falling price

Analysts expect earnings of **\$2.00** per share and the stock trades at **\$40**
(a P/E of 20, next lesson). The company reports **\$1.80** — still a solid profit.

If investors keep paying 20× earnings: 20 × \$1.80 = **\$36** — a 10% fall. If they
also worry that growth is slowing and only pay 18×: 18 × \$1.80 = **\$32.40**, a
19% fall. Same company, same factories, very different price — because the
*future* looks different.

### Why interest rates matter

A stock's value comes from profits far in the future. When safe savings pay 5%
instead of 1%, a dollar of profit ten years away is worth less today (you could
just earn interest instead), so investors pay less for stocks — especially
growth companies whose profits are mostly far away.

### Common misconceptions

* *"The company is great, so the stock will go up."* If everyone already knows,
  it's in the price.
* *"Prices move for a reason I can always find."* Day to day, a lot of movement is
  just sentiment and noise.

**Try it:** the valuation practice computes how a change in earnings or in the
P/E multiple changes the price.
""",

"Market Capitalization and Share Price": r"""
## Going deeper

### Analogy: a cake cut into slices

A huge wedding cake cut into 1,000 tiny slices has cheap slices; a small cake cut
into 4 has expensive ones. The **slice price** tells you nothing about the size
of the cake — you need slice price × number of slices. That's market cap.

### Stock splits prove the point

A company trading at \$600 does a **3-for-1 split**: every share becomes 3 shares.

* Before: \$600 × 10 million shares = \$6 billion market cap.
* After: \$200 × 30 million shares = **\$6 billion** — unchanged.

Nothing about the business changed; the cake was just cut into more slices. A
split makes each share cheaper to buy, not the company cheaper.

### Rough size buckets (US conventions, approximate)

| Bucket | Market cap |
|---|---|
| Large-cap | above ≈ \$10 billion |
| Mid-cap | ≈ \$2–10 billion |
| Small-cap | ≈ \$250 million–2 billion |

Exact cut-offs vary by index provider and change over time.

### Enterprise value (a peek ahead)

Buying a whole company also means taking over its debts and getting its cash.
Professionals therefore also use **enterprise value = market cap + debt − cash**.
Two companies with the same market cap can be very different if one is drowning
in debt.

**Try it:** *Practice — Market Cap, EPS and P/E*.
""",

"Valuation Basics Earnings and the P-E Ratio": r"""
## Going deeper

### Analogy: buying a vending machine

A vending machine earns \$1,000 a year. If you pay \$20,000 for it, you're paying
**20 times** its yearly earnings — a P/E of 20 — and it takes 20 years of profit to
earn your money back (if nothing changes). Pay \$10,000 and it's a P/E of 10. A
higher P/E only makes sense if you expect the machine's earnings to **grow**.

### Earnings yield: P/E turned upside down

```text
earnings yield = EPS / price = 1 / (P/E)
```

A P/E of 20 means an earnings yield of 5%; a P/E of 10 means 10%. Flipping it
lets you compare a stock roughly with a savings rate or bond yield.

### Worked example: comparing two companies

| | Company X | Company Y |
|---|---|---|
| Price | \$90 | \$30 |
| Earnings | \$450 million | \$600 million |
| Shares | 100 million | 200 million |
| EPS | \$4.50 | \$3.00 |
| P/E | **20** | **10** |

X's share price is three times Y's, but the useful comparison is the P/E: you
pay \$20 per dollar of X's profit and \$10 for Y's. X is "expensive" — justified
only if its profits are expected to grow much faster.

### Trailing vs forward P/E

* **Trailing P/E** uses the last 12 months' actual earnings.
* **Forward P/E** uses analysts' forecasts for the next 12 months.

A growing company has a lower forward P/E than trailing P/E.

**Try it:** *Practice — Market Cap, EPS and P/E*.
""",

"Bull Markets, Bear Markets, and Volatility": r"""
## Going deeper

### Analogy: a mountain hike

A long hike uphill (a bull market) still has dips into valleys (corrections), and
sometimes a steep descent (a bear market) before the trail climbs again. Looking
at your altimeter every minute (checking prices hourly) makes the hike feel
scarier than it is.

### The asymmetry of losses

Losses and recoveries aren't symmetric:

| Fall | Gain needed to get back |
|---|---|
| −10% | +11.1% |
| −20% | +25% |
| −50% | **+100%** |

That's why big drawdowns matter so much, and why avoiding ruin beats chasing
the last bit of return.

### Measuring it

* **Daily return** = today's price / yesterday's price − 1.
* **Volatility** = the standard deviation of returns; annualised for daily data as
  `daily std × √252` (≈ 252 trading days a year). Broad stock markets have
  historically been in the rough range of 15–20% a year; single stocks are often
  much higher.
* **Drawdown** = how far the price is below its highest point so far. The
  **maximum drawdown** is the worst such fall over a period.
* A **bear market** is a drawdown of 20% or more; a **correction** 10% or more.

**Try it:** *Practice — Returns, Volatility and Drawdowns* computes all four from a
price series.
""",

"Reading a Stock Quote and Ticker": r"""
## Going deeper

### Analogy: a car's dashboard

A quote is a dashboard: speed (last price), how much you sped up since the last
stop (day change), the trip's top and bottom speeds (high/low), and odometer-like
context (52-week range, market cap). No single gauge tells you if the trip is
going well — you read them together.

### Two calculations worth doing yourself

```text
day change %   = (last − previous close) / previous close
52-week position = (last − 52w low) / (52w high − 52w low)
```

For the sample quote: (50.00 − 48.50) / 48.50 = **+3.09%**, and
(50 − 35) / (62 − 35) = **56%** of the way from the year's low to its high.

### Reading volume

Volume only means something **relative to normal**. 2 million shares is huge for a
stock that usually trades 200,000 a day, and quiet for one that trades 50
million. A big price move on unusually high volume usually reflects real news.

### Common misconceptions

* *"It's near its 52-week low, so it's cheap."* It might be low for a good reason.
* *"Day change shows how the company did today."* It shows how the **price** did.

**Try it:** *Practice — Quotes, Moving Averages and Trends*.
""",

"Stock Charts and Basic Trends": r"""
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
""",

"Indexes and the Overall Market": r"""
## Going deeper

### Analogy: a class's average grade

An index is like a class's average score. But *how* you average matters: if the
tallest students' scores counted more, the "average" would mostly reflect them.
Indexes make exactly that choice.

### Two ways to build an index

* **Price-weighted** (the Dow): add up share prices and divide by a *divisor*.
  A \$500 stock moves the index ten times more than a \$50 stock — regardless of
  company size.
* **Market-cap-weighted** (the S&P 500, most modern indexes): each company counts
  in proportion to its market cap. The biggest companies dominate.

**Worked example.** Two stocks: A at \$100 (1 billion shares), B at \$10 (50 billion
shares). A rises 10%, B is flat.

* Price-weighted: (110 + 10) / (100 + 10) − 1 = **+9.1%** — A dominates.
* Cap-weighted: caps are \$100B and \$500B; new total \$610B vs \$600B → **+1.7%** —
  B, the much bigger company, dominates.

Same day, very different "market" moves.

### Why the divisor changes

When a Dow stock splits 2-for-1, its price halves overnight, but the index must
not jump. The divisor is adjusted so the index level stays the same.

**Try it:** *Practice — Building an Index*.
""",

"Investing vs Trading": r"""
## Going deeper

### Analogy: planting an orchard vs flipping fruit at the market

An investor plants trees and waits for them to bear fruit for years. A trader
buys fruit in the morning and tries to resell it by evening at a slightly higher
price — paying stall fees every time, competing with professional wholesalers.

### Worked example: the cost of activity

Suppose each round trip (buy + sell) costs 0.2% in spread and fees.

| Round trips per year | Yearly cost |
|---|---|
| 1 | ≈ 0.2% |
| 50 (weekly) | ≈ 9.5% |
| 250 (daily) | ≈ 39% |

A daily trader must beat the market by almost 40% a year **just to break even
with doing nothing** — before taxes.

### The power of time

```text
future value = amount × (1 + r)^years
```

\$1,000 at 7% a year: 10 years → \$1,967; 20 years → \$3,870; 30 years → \$7,612.
The last ten years add more than the first twenty. Compounding rewards
patience, and every withdrawal or cost interrupts it.

**Try it:** *Practice — Compounding, Fees and Dollar-Cost Averaging*.
""",

"Diversification and Risk": r"""
## Going deeper

### Analogy: an umbrella and sunscreen seller

A shop selling only umbrellas does well in rainy years and badly in sunny ones.
A shop selling both umbrellas and sunscreen earns steadily in any weather. Owning
companies that don't all struggle at the same time smooths your results.

### The maths behind "many baskets"

For *n* stocks held in equal amounts, each with volatility σ and average
correlation ρ between pairs, the portfolio's variance is

```text
σ_p² = σ²/n + (1 − 1/n) · ρ · σ²
```

* The first term (company-specific risk) **shrinks as n grows**.
* The second term (market risk) **never goes below ρσ²**, however many stocks you
  own.

**Worked example.** σ = 30%, ρ = 0.3:

| Stocks | Portfolio volatility |
|---|---|
| 1 | 30.0% |
| 10 | 18.2% |
| 30 | 17.1% |
| ∞ | 16.4% (= 30% × √0.3) |

Most of the benefit comes from the first 20–30 holdings; after that you're mostly
left with market risk — exactly the two kinds of risk in this lesson.

**Try it:** *Practice — Why Diversification Works* computes and simulates this.
""",

"Index Funds and ETFs for Beginners": r"""
## Going deeper

### Analogy: a buffet vs ordering à la carte

Picking stocks is ordering dishes one by one and hoping each is good. An index
fund is the buffet: a little of everything for one low price. You won't get only
the best dish — but you won't get only the worst one either.

### Fee drag, calculated

If the market returns *r* per year and the fund charges fee *f*, you earn roughly
*r − f*:

```text
$10,000 for 30 years at 7%:
  fee 0.05% → 10,000 × 1.0695^30 ≈ $75,000
  fee 1.00% → 10,000 × 1.06^30   ≈ $57,400
```

A 1% fee — which sounds tiny — costs about **\$17,600**, almost a quarter of the
final value.

### Index fund vs ETF

| | Index mutual fund | ETF |
|---|---|---|
| Trades | Once a day, at the closing value | All day on an exchange, like a stock |
| Minimums | Sometimes | Usually just one share's price (or fractional shares) |
| Costs | Expense ratio | Expense ratio + spread |

Both can be excellent; the key questions are the **expense ratio**, how broad the
index is, and whether you'll be tempted to trade an ETF too often.

**Try it:** *Practice — Compounding, Fees and Dollar-Cost Averaging*.
""",

"Managing Risk and Avoiding Common Beginner Mistakes": r"""
## Going deeper

### Analogy: wearing a seatbelt

You don't put a seatbelt on because you expect a crash — you do it so that one
bad moment can't end the trip. An emergency fund, diversification and avoiding
leverage are your seatbelts.

### Worked example: dollar-cost averaging

Invest \$100 a month for four months at these prices:

| Month | Price | Shares bought |
|---|---|---|
| 1 | \$10 | 10.00 |
| 2 | \$8 | 12.50 |
| 3 | \$5 | 20.00 |
| 4 | \$8 | 12.50 |

Total: \$400 for 55 shares → average cost **\$7.27**, below the average price of
\$7.75. Fixed amounts buy more shares when prices are low. At \$8 in month 4 the
position is worth \$440 — a gain, even though the price never got back to \$10.

### A simple personal checklist

1. Do I have 3–6 months of expenses in cash first?
2. Will I need this money within 5 years? If yes, not stocks.
3. Is any single holding more than a small share of my portfolio?
4. Do I understand what I'm buying, in one sentence?
5. Am I acting on a plan — or on excitement or fear?

**Try it:** the compounding practice includes a dollar-cost-averaging function.
""",
}
