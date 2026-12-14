"""New practice (Python) and quiz topics for the stocks course.

PRACTICE[module_index] / QUIZ[module_index] are appended to that module.
"""

PRACTICE = {0: [], 1: [], 2: [], 3: [], 4: []}
QUIZ = {}

# ======================================================================= M1
PRACTICE[0].append({
"title": "Practice - Ownership, Dividends and Dilution",
"lesson": r"""
# Practice: Ownership, Dividends and Dilution

> Hands-on companion to *What a Stock Is*, *Shareholders, Ownership, and
> Dividends* and *Common vs Preferred Stock*.

Everything in this module boils down to a handful of formulas. Writing them as
code makes you notice the details — like *dividends per quarter vs per year*, or
*who gets paid first*.

```text
ownership %        = your shares / shares outstanding
dividend income    = dividend per share × shares
dividend yield     = annual dividend per share / price
total return       = (sell − buy + dividends per share) / buy
after issuing k new shares:   ownership = your shares / (outstanding + k)
```

### The payout waterfall

When a company distributes cash, **preferred** shareholders are paid their fixed
dividend first; whatever is left (if anything) goes to **common** shareholders,
split equally per share. If there isn't enough for the preferred dividend, the
preferred holders share whatever there is and common holders get nothing.

### Worked check

Owning 1,000 of 1,000,000 shares → 0.1%. After 250,000 new shares → 0.08%. A
\$50 stock paying \$0.50 a quarter yields \$2 / \$50 = 4% a year.

Round money to cents **only when displaying**, never in the middle of a
calculation — rounding early accumulates errors. The tests compare with a small
tolerance instead.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement the basic shareholder arithmetic. Percentages are returned as fractions (0.04 means 4%).

1. `ownership(shares, outstanding)` — your fraction of the company. Raise `ValueError` if `outstanding <= 0`
   or `shares > outstanding` or `shares < 0`.
2. `dividend_income(div_per_share, shares, payments_per_year=1)` — yearly cash received.
3. `dividend_yield(annual_div, price)` — raise `ValueError` if `price <= 0`.
4. `total_return(buy, sell, dividends_per_share=0.0)` — `(sell - buy + dividends) / buy`.
5. `ownership_after_issue(shares, outstanding, new_shares)` — ownership after the company issues `new_shares`.
6. `ipo(founder_shares, new_shares, price)` → dict with keys `raised`, `outstanding`, `founder_pct`.
7. `payout_waterfall(cash, preferred_shares, preferred_div, common_shares)` → `(per_preferred, per_common)`:
   preferred holders are paid up to `preferred_div` each first, and the remainder is split across common shares.
""",
"starter": """
def ownership(shares, outstanding):
    raise NotImplementedError

def dividend_income(div_per_share, shares, payments_per_year=1):
    raise NotImplementedError

def dividend_yield(annual_div, price):
    raise NotImplementedError

def total_return(buy, sell, dividends_per_share=0.0):
    raise NotImplementedError

def ownership_after_issue(shares, outstanding, new_shares):
    raise NotImplementedError

def ipo(founder_shares, new_shares, price):
    raise NotImplementedError

def payout_waterfall(cash, preferred_shares, preferred_div, common_shares):
    raise NotImplementedError
""",
"answer": """
def ownership(shares, outstanding):
    if outstanding <= 0 or shares < 0 or shares > outstanding:
        raise ValueError("need 0 <= shares <= outstanding and outstanding > 0")
    return shares / outstanding

def dividend_income(div_per_share, shares, payments_per_year=1):
    return div_per_share * shares * payments_per_year

def dividend_yield(annual_div, price):
    if price <= 0:
        raise ValueError("price must be positive")
    return annual_div / price

def total_return(buy, sell, dividends_per_share=0.0):
    return (sell - buy + dividends_per_share) / buy

def ownership_after_issue(shares, outstanding, new_shares):
    return ownership(shares, outstanding + new_shares)

def ipo(founder_shares, new_shares, price):
    total = founder_shares + new_shares
    return {"raised": new_shares * price, "outstanding": total, "founder_pct": founder_shares / total}

def payout_waterfall(cash, preferred_shares, preferred_div, common_shares):
    owed = preferred_shares * preferred_div
    if cash <= owed:
        per_pref = cash / preferred_shares if preferred_shares else 0.0
        return per_pref, 0.0
    per_common = (cash - owed) / common_shares if common_shares else 0.0
    return (preferred_div if preferred_shares else 0.0), per_common
""",
"tests": [
"""
assert abs(ownership(1000, 1_000_000) - 0.001) < 1e-15
assert abs(ownership_after_issue(1000, 1_000_000, 250_000) - 0.0008) < 1e-15
for bad in ((5, 0), (11, 10), (-1, 10)):
    try:
        ownership(*bad)
    except ValueError:
        pass
    else:
        raise AssertionError(f"ownership{bad} should raise")
""",
"""
assert dividend_income(0.50, 100, payments_per_year=4) == 200.0
assert abs(dividend_yield(2.0, 50.0) - 0.04) < 1e-12
assert abs(total_return(50, 54, 2.0) - 0.12) < 1e-12
assert abs(total_return(50, 45) + 0.10) < 1e-12
try:
    dividend_yield(1.0, 0)
except ValueError:
    pass
else:
    raise AssertionError("zero price must raise")
""",
"""
r = ipo(8_000_000, 2_000_000, 25.0)
assert r == {"raised": 50_000_000.0, "outstanding": 10_000_000, "founder_pct": 0.8}, r
""",
"""
assert payout_waterfall(3_000_000, 100_000, 5.0, 1_000_000) == (5.0, 2.5)
p, c = payout_waterfall(400_000, 100_000, 5.0, 1_000_000)
assert (p, c) == (4.0, 0.0), (p, c)
assert payout_waterfall(500_000, 100_000, 5.0, 1_000_000) == (5.0, 0.0)
assert payout_waterfall(1_000_000, 0, 5.0, 500_000) == (0.0, 2.0)     # no preferred at all
""",
],
"hint": "In the waterfall, compute what preferred is owed first; if cash doesn't cover it, preferred split the cash and common get 0.",
},
})

QUIZ[0] = {
"title": "Module Quiz - What Is a Stock",
"lesson": r"""
# Module Quiz: What Is a Stock?

Check the core ideas of the first module before moving on: ownership, how
companies raise money, how shareholders earn returns, and common vs preferred
stock. Every question has a short explanation, so a wrong answer still teaches
something.
""",
"study": {"kind": "quiz", "questions": [
 {"q": "You buy 100 shares of a well-known company through your broker. Where does your money go?",
  "choices": ["To the company, to fund its growth", "To another investor who sold you the shares", "To the stock exchange", "To the government"],
  "answer": 1, "why": "Almost all trading is on the secondary market: you buy existing shares from another investor."},
 {"q": "A company has 10 million shares and issues 2.5 million new ones. You own 100,000 shares. What happens to your ownership?",
  "choices": ["Stays at 1%", "Falls from 1% to 0.8%", "Rises because the company has more money", "Falls to 0%"],
  "answer": 1, "why": "100,000 / 12.5 million = 0.8%: dilution shrinks your slice of the pie."},
 {"q": "You bought at $40, received $2 of dividends, and sold at $42. What is your total return?",
  "choices": ["5%", "10%", "2%", "42%"],
  "answer": 1, "why": "(42 − 40 + 2) / 40 = 10%."},
 {"q": "A stock's dividend yield jumps from 3% to 6% without any change in the dividend. What happened?",
  "choices": ["The company doubled its profits", "The share price roughly halved", "The company issued preferred stock", "Nothing — yields move randomly"],
  "answer": 1, "why": "Yield = dividend / price; with the dividend fixed, a doubled yield means a halved price — often a warning sign."},
 {"q": "Which statement about preferred stock is usually true?",
  "choices": ["It has more votes than common stock", "Its fixed dividend is paid before any common dividend", "It rises fastest when the company booms", "It is what most beginners buy"],
  "answer": 1, "why": "Preferred trades voting and upside for priority on a fixed dividend."},
]},
}

# ======================================================================= M2
PRACTICE[1].append({
"title": "Practice - An Order Book Simulator",
"lesson": r"""
# Practice: An Order Book Simulator

> Hands-on companion to the whole *Where and How Stocks Trade* module.

An exchange's matching engine is surprisingly simple to sketch. It keeps two
sorted lists:

* **bids** — buy offers, best (highest) price first;
* **asks** — sell offers, best (lowest) price first.

Each level is `(price, size)`.

```text
bids                 asks
49.98 × 200          50.02 × 100   ← best ask
49.95 × 300          50.05 × 400
```

### What you'll build

* **best bid / best ask / spread / mid / spread %** — reading the top of the book.
* **market buy** — "walk" the asks from the best price upward until the quantity
  is filled. Report the average price; the difference from the best ask is
  **slippage**.
* **limit buy** — fill against asks priced **at or below** your limit; any
  unfilled remainder **rests** in the bids at your limit price.
* **stop-loss** — scan a series of prices; the stop triggers at the first price
  at or below the stop level and you sell at **that** price (which may be well
  below the stop if the price gapped down).
* **round-trip cost** — buy at the ask and immediately sell at the bid.

### Analogy: a farmers' market

Sellers stand in a line ordered by price, cheapest first. A shopper who says
"give me 10 kg, whatever the price" buys out the cheapest stall, then the next
one, and so on — paying more per kilo the more they want. That's a market order
walking the book.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement a tiny order book. `bids` and `asks` are lists of `(price, size)`; keep bids sorted by price descending
and asks ascending.

1. `OrderBook(bids, asks)` — store sorted copies.
2. `best_bid()`, `best_ask()`, `spread()`, `mid()`, `spread_pct()` (spread / mid).
3. `market_buy(qty)` → `(filled_qty, avg_price)`. Consume asks from the best price and remove/decrease levels.
   If the book runs out, fill what's available. The avg price is `0.0` if nothing filled.
4. `limit_buy(qty, limit)` → `(filled_qty, avg_price)`. Fill only against asks with price `<= limit`.
   Add the unfilled remainder as a bid at `limit` (merge with an existing level at the same price) and keep bids sorted.
5. `stop_loss_exit(prices, stop)` → `(index, price)` of the first price `<= stop`, or `None` if never triggered.
6. `round_trip_cost(bid, ask, shares)` → money lost buying `shares` at the ask and selling at the bid.
""",
"starter": """
from typing import List, Optional, Tuple

class OrderBook:
    def __init__(self, bids: List[Tuple[float, int]], asks: List[Tuple[float, int]]):
        raise NotImplementedError

def stop_loss_exit(prices, stop) -> Optional[Tuple[int, float]]:
    raise NotImplementedError

def round_trip_cost(bid, ask, shares):
    raise NotImplementedError
""",
"answer": """
from typing import List, Optional, Tuple

class OrderBook:
    def __init__(self, bids: List[Tuple[float, int]], asks: List[Tuple[float, int]]):
        self.bids = sorted(([p, s] for p, s in bids), key=lambda x: -x[0])
        self.asks = sorted(([p, s] for p, s in asks), key=lambda x: x[0])

    def best_bid(self):
        return self.bids[0][0]

    def best_ask(self):
        return self.asks[0][0]

    def spread(self):
        return self.best_ask() - self.best_bid()

    def mid(self):
        return (self.best_ask() + self.best_bid()) / 2

    def spread_pct(self):
        return self.spread() / self.mid()

    def _take_asks(self, qty, limit=None):
        filled, cost = 0, 0.0
        while qty > filled and self.asks and (limit is None or self.asks[0][0] <= limit):
            price, size = self.asks[0]
            take = min(size, qty - filled)
            filled += take
            cost += take * price
            if take == size:
                self.asks.pop(0)
            else:
                self.asks[0][1] = size - take
        return filled, (cost / filled if filled else 0.0)

    def market_buy(self, qty):
        return self._take_asks(qty)

    def limit_buy(self, qty, limit):
        filled, avg = self._take_asks(qty, limit)
        rest = qty - filled
        if rest > 0:
            for level in self.bids:
                if level[0] == limit:
                    level[1] += rest
                    break
            else:
                self.bids.append([limit, rest])
                self.bids.sort(key=lambda x: -x[0])
        return filled, avg

def stop_loss_exit(prices, stop) -> Optional[Tuple[int, float]]:
    for i, p in enumerate(prices):
        if p <= stop:
            return i, p
    return None

def round_trip_cost(bid, ask, shares):
    return (ask - bid) * shares
""",
"tests": [
"""
b = OrderBook([(49.95, 300), (49.98, 200)], [(50.05, 400), (50.02, 100)])
assert b.best_bid() == 49.98 and b.best_ask() == 50.02
assert abs(b.spread() - 0.04) < 1e-9 and abs(b.mid() - 50.0) < 1e-9
assert abs(b.spread_pct() - 0.0008) < 1e-9
small = OrderBook([(4.00, 100)], [(4.20, 100)])
assert abs(small.spread_pct() - 0.2 / 4.1) < 1e-12
""",
"""
b = OrderBook([(20.00, 100)], [(20.05, 100), (20.08, 200), (20.15, 500)])
q, avg = b.market_buy(250)
assert q == 250 and abs(avg - 20.068) < 1e-9, avg
assert b.best_ask() == 20.08 and b.asks[0][1] == 50          # 150 of the 200 taken
q, avg = b.market_buy(10_000)
assert q == 550 and b.asks == []                              # book exhausted
assert OrderBook([(1, 1)], []).market_buy(5) == (0, 0.0)
""",
"""
b = OrderBook([(20.00, 100)], [(20.05, 100), (20.08, 200)])
q, avg = b.limit_buy(250, 20.06)
assert q == 100 and avg == 20.05
assert b.best_bid() == 20.06 and b.bids[0][1] == 150          # remainder rests as the new best bid
q, avg = b.limit_buy(50, 19.90)
assert q == 0 and avg == 0.0 and [19.90, 50] in b.bids
assert [p for p, _ in b.bids] == sorted([p for p, _ in b.bids], reverse=True)
b.limit_buy(25, 20.06)
assert b.bids[0] == [20.06, 175]                              # merged into the same level
""",
"""
assert stop_loss_exit([100, 97, 93, 91, 95], 90) is None
assert stop_loss_exit([100, 95, 89.5, 85], 90) == (2, 89.5)
assert stop_loss_exit([100, 80, 85], 90) == (1, 80)           # gap down: sold well below the stop
assert abs(round_trip_cost(20.00, 20.05, 100) - 5.0) < 1e-9
""",
],
"hint": "Store levels as mutable [price, size] lists. Walking the asks: take min(size, remaining), pop the level when it's emptied.",
},
})

QUIZ[1] = {
"title": "Module Quiz - Where and How Stocks Trade",
"lesson": r"""
# Module Quiz: Where and How Stocks Trade

Exchanges, brokers, the bid/ask spread, and order types. Work out the numbers
on paper where you need to — that's the point.
""",
"study": {"kind": "quiz", "questions": [
 {"q": "Bid $30.00, ask $30.06. You buy 200 shares with a market order and immediately sell them. Roughly what did the spread cost you?",
  "choices": ["$0.06", "$6", "$12", "Nothing, commissions are zero"],
  "answer": 2, "why": "0.06 × 200 = $12: the spread is a real cost even with zero commission."},
 {"q": "Which order guarantees the PRICE but not that it will fill?",
  "choices": ["Market order", "Limit order", "Stop order", "Margin order"],
  "answer": 1, "why": "A limit order only fills at your price or better — it might never fill."},
 {"q": "Your stop-loss is at $45. The stock closes at $50, then opens at $38 after bad news. What happens?",
  "choices": ["You sell at exactly $45", "Nothing — the stop was skipped", "The stop triggers and you sell near $38", "Your broker buys more shares"],
  "answer": 2, "why": "A triggered stop becomes a market order; after a gap it fills near the new price."},
 {"q": "With $4,000 of your own and $4,000 borrowed on margin, your $8,000 of stock falls 25%. What is your loss on your own money?",
  "choices": ["25%", "50%", "12.5%", "100%"],
  "answer": 1, "why": "Position falls $2,000; your equity goes from $4,000 to $2,000: −50%. Leverage doubles the loss."},
 {"q": "Why do thinly traded stocks usually have wide spreads?",
  "choices": ["Exchanges charge them more", "Few buyers and sellers means less competition to offer better prices", "They are always more expensive companies", "Regulation requires it"],
  "answer": 1, "why": "Liquidity — many participants competing — is what squeezes spreads down."},
]},
}

# ======================================================================= M3
PRACTICE[2].append({
"title": "Practice - Market Cap, EPS and P-E",
"lesson": r"""
# Practice: Market Cap, EPS and P/E

> Hands-on companion to *Market Capitalization and Share Price*, *Valuation
> Basics* and *What Moves a Stock's Price*.

```text
market cap       = price × shares outstanding
EPS              = earnings / shares outstanding
P/E              = price / EPS
earnings yield   = EPS / price
implied price    = P/E multiple × EPS
after an n-for-1 split:  price / n,  shares × n,  market cap unchanged
enterprise value = market cap + debt − cash
```

### The two levers of a stock's price

`price = P/E × EPS`, so a price can move because **earnings change** or because the
**multiple investors are willing to pay changes** (mood, interest rates, growth
expectations). In the exercise you'll split a price move into these two parts —
the same way professional analysts explain a stock's year.

### A note on negative earnings

P/E is meaningless for a loss-making company (a negative P/E isn't "cheap"). Real
data sites show "n/a". Your function should return `None` in that case rather
than a misleading number.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement valuation basics.

1. `market_cap(price, shares)`, `eps(earnings, shares)`.
2. `pe(price, eps_value)` → `price / eps`, or `None` if `eps_value <= 0`.
3. `earnings_yield(price, eps_value)` → `eps / price`.
4. `split(price, shares, n)` → `(new_price, new_shares)` for an n-for-1 split.
5. `enterprise_value(market_cap_value, debt, cash)`.
6. `cheapest_by_pe(companies)` — `companies` is a list of dicts with keys `name`, `price`, `earnings`, `shares`.
   Return the names of companies with positive earnings sorted by P/E ascending. Leave out the loss-makers.
7. `price_after(price, old_eps, new_eps, new_pe=None)` — the new price if investors keep the same P/E
   (when `new_pe` is None) or switch to `new_pe`.
8. `decompose_move(old_price, old_eps, new_price, new_eps)` → `(earnings_effect, multiple_effect)`, as fractions, where
   `earnings_effect = new_eps/old_eps - 1` and `multiple_effect = (new_price/new_eps) / (old_price/old_eps) - 1`.
   It holds that `(1+e)*(1+m) = new_price/old_price`.
""",
"starter": """
def market_cap(price, shares):
    raise NotImplementedError

def eps(earnings, shares):
    raise NotImplementedError

def pe(price, eps_value):
    raise NotImplementedError

def earnings_yield(price, eps_value):
    raise NotImplementedError

def split(price, shares, n):
    raise NotImplementedError

def enterprise_value(market_cap_value, debt, cash):
    raise NotImplementedError

def cheapest_by_pe(companies):
    raise NotImplementedError

def price_after(price, old_eps, new_eps, new_pe=None):
    raise NotImplementedError

def decompose_move(old_price, old_eps, new_price, new_eps):
    raise NotImplementedError
""",
"answer": """
def market_cap(price, shares):
    return price * shares

def eps(earnings, shares):
    return earnings / shares

def pe(price, eps_value):
    if eps_value <= 0:
        return None
    return price / eps_value

def earnings_yield(price, eps_value):
    return eps_value / price

def split(price, shares, n):
    return price / n, shares * n

def enterprise_value(market_cap_value, debt, cash):
    return market_cap_value + debt - cash

def cheapest_by_pe(companies):
    rows = []
    for c in companies:
        e = eps(c["earnings"], c["shares"])
        ratio = pe(c["price"], e)
        if ratio is not None:
            rows.append((ratio, c["name"]))
    return [name for _, name in sorted(rows)]

def price_after(price, old_eps, new_eps, new_pe=None):
    multiple = price / old_eps if new_pe is None else new_pe
    return multiple * new_eps

def decompose_move(old_price, old_eps, new_price, new_eps):
    e = new_eps / old_eps - 1
    m = (new_price / new_eps) / (old_price / old_eps) - 1
    return e, m
""",
"tests": [
"""
assert market_cap(5, 10_000_000_000) == 50_000_000_000
assert market_cap(500, 1_000_000) == 500_000_000
assert eps(100_000_000, 50_000_000) == 2.0 and pe(40, 2.0) == 20.0
assert pe(40, 0) is None and pe(40, -1.5) is None
assert abs(earnings_yield(40, 2.0) - 0.05) < 1e-12
""",
"""
p, s = split(600, 10_000_000, 3)
assert (p, s) == (200.0, 30_000_000) and market_cap(p, s) == market_cap(600, 10_000_000)
assert enterprise_value(1_000, 300, 100) == 1_200
""",
"""
cos = [
  {"name": "X", "price": 90, "earnings": 450e6, "shares": 100e6},
  {"name": "Y", "price": 30, "earnings": 600e6, "shares": 200e6},
  {"name": "Z", "price": 12, "earnings": -50e6, "shares": 10e6},
  {"name": "W", "price": 50, "earnings": 200e6, "shares": 50e6},
]
assert cheapest_by_pe(cos) == ["Y", "W", "X"]          # P/E 10, 12.5, 20; Z loses money
""",
"""
assert abs(price_after(40, 2.0, 1.8) - 36.0) < 1e-9
assert abs(price_after(40, 2.0, 1.8, new_pe=18) - 32.4) < 1e-9
e, m = decompose_move(40, 2.0, 32.4, 1.8)
assert abs(e + 0.10) < 1e-12 and abs(m + 0.10) < 1e-12
assert abs((1 + e) * (1 + m) - 32.4 / 40) < 1e-12
""",
],
"hint": "price_after: keep the old multiple price/old_eps unless new_pe is given, then multiply by new_eps.",
},
})

PRACTICE[2].append({
"title": "Practice - Returns, Volatility and Drawdowns",
"lesson": r"""
# Practice: Returns, Volatility and Drawdowns

> Hands-on companion to *Bull Markets, Bear Markets, and Volatility*.

Given a list of daily closing prices, a handful of numbers summarise the ride:

```text
return_t        = p_t / p_{t−1} − 1
cumulative      = p_last / p_first − 1
volatility      = standard deviation of daily returns   (population std)
annualised vol  = daily vol × √252
drawdown_t      = p_t / max(p_0..p_t) − 1          (≤ 0)
max drawdown    = the most negative drawdown
```

### Analogy: a boat on waves

**Return** is how far the boat travelled; **volatility** is how much it rocked
along the way; **drawdown** is how far it sank below its highest point on the
waves. Two boats can arrive at the same place — one smoothly, one after nearly
capsizing.

### Recovery maths

After a drawdown `d` (e.g. −0.5), the gain needed to recover is `1/(1+d) − 1`
(+100% for −50%). You'll write that too, and label each drawdown episode as
"correction" (≤ −10%) or "bear market" (≤ −20%).
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement return and risk measures for a price series (a list of positive floats).

1. `returns(prices)` → list of `p[t]/p[t-1] - 1` (one shorter than prices).
2. `cumulative_return(prices)`.
3. `volatility(rets)` → population standard deviation (use `statistics.pstdev`). `annualised_vol(rets, periods=252)`.
4. `drawdowns(prices)` → list of `p_t / running_max - 1` (same length as prices, first is 0.0).
5. `max_drawdown(prices)` → the minimum of `drawdowns` (a number ≤ 0).
6. `recovery_needed(dd)` → gain needed to recover from drawdown `dd`.
7. `classify(dd)` → `"bear market"` if `dd <= -0.20`, `"correction"` if `dd <= -0.10`, else `"normal"`.
""",
"starter": """
import math, statistics

def returns(prices):
    raise NotImplementedError

def cumulative_return(prices):
    raise NotImplementedError

def volatility(rets):
    raise NotImplementedError

def annualised_vol(rets, periods=252):
    raise NotImplementedError

def drawdowns(prices):
    raise NotImplementedError

def max_drawdown(prices):
    raise NotImplementedError

def recovery_needed(dd):
    raise NotImplementedError

def classify(dd):
    raise NotImplementedError
""",
"answer": """
import math, statistics

def returns(prices):
    return [b / a - 1 for a, b in zip(prices, prices[1:])]

def cumulative_return(prices):
    return prices[-1] / prices[0] - 1

def volatility(rets):
    return statistics.pstdev(rets)

def annualised_vol(rets, periods=252):
    return volatility(rets) * math.sqrt(periods)

def drawdowns(prices):
    out, peak = [], prices[0]
    for p in prices:
        peak = max(peak, p)
        out.append(p / peak - 1)
    return out

def max_drawdown(prices):
    return min(drawdowns(prices))

def recovery_needed(dd):
    return 1 / (1 + dd) - 1

def classify(dd):
    if dd <= -0.20:
        return "bear market"
    if dd <= -0.10:
        return "correction"
    return "normal"
""",
"tests": [
"""
r = returns([100, 110, 99])
assert abs(r[0] - 0.10) < 1e-12 and abs(r[1] + 0.10) < 1e-12
assert abs(cumulative_return([100, 110, 99]) + 0.01) < 1e-12     # +10% then -10% is a LOSS
""",
"""
import math
assert volatility([0.01, -0.01, 0.01, -0.01]) == 0.01
assert abs(annualised_vol([0.01, -0.01]) - 0.01 * math.sqrt(252)) < 1e-12
""",
"""
p = [100, 120, 90, 60, 130, 117]
dd = drawdowns(p)
assert dd[0] == 0.0 and dd[1] == 0.0 and abs(dd[3] + 0.5) < 1e-12 and dd[4] == 0.0
assert abs(dd[5] + 0.1) < 1e-12
assert abs(max_drawdown(p) + 0.5) < 1e-12
assert abs(recovery_needed(-0.5) - 1.0) < 1e-12 and abs(recovery_needed(-0.2) - 0.25) < 1e-12
""",
"""
assert classify(-0.25) == "bear market" and classify(-0.2) == "bear market"
assert classify(-0.12) == "correction" and classify(-0.05) == "normal"
import random
rng = random.Random(0)
prices = [100.0]
for _ in range(2000):
    prices.append(prices[-1] * (1 + rng.gauss(0.0003, 0.01)))
v = annualised_vol(returns(prices))
assert 0.14 < v < 0.18, v                                         # simulated ≈ 1% daily ≈ 16% a year
assert max_drawdown(prices) <= 0 and len(drawdowns(prices)) == len(prices)
""",
],
"hint": "For drawdowns keep a running peak: peak = max(peak, p); drawdown = p / peak - 1.",
},
})

QUIZ[2] = {
"title": "Module Quiz - What Drives Stock Prices",
"lesson": r"""
# Module Quiz: What Drives Stock Prices

Expectations, market cap, P/E and volatility.
""",
"study": {"kind": "quiz", "questions": [
 {"q": "Company A trades at $8 with 20 billion shares; company B at $400 with 50 million shares. Which is larger?",
  "choices": ["B, its shares are 50 times more expensive", "A — $160 billion vs $20 billion", "They are the same size", "Impossible to tell"],
  "answer": 1, "why": "Market cap = price × shares: A is $160B, B is $20B."},
 {"q": "A stock trades at $60 with EPS of $3. What are its P/E and earnings yield?",
  "choices": ["P/E 20, yield 5%", "P/E 3, yield 33%", "P/E 0.05, yield 20%", "P/E 180, yield 0.5%"],
  "answer": 0, "why": "60/3 = 20; 3/60 = 5%."},
 {"q": "A company beats last year's profit but the stock falls 8% on the news. The most likely reason?",
  "choices": ["The exchange made an error", "Results came in below what investors expected", "Profits don't affect prices", "The company paid a dividend"],
  "answer": 1, "why": "Prices react to surprises relative to expectations, not to whether news is good in absolute terms."},
 {"q": "A stock falls 40%. What gain is needed to get back to where it started?",
  "choices": ["40%", "about 67%", "60%", "100%"],
  "answer": 1, "why": "1/0.6 − 1 ≈ 66.7% — losses and recoveries are asymmetric."},
 {"q": "Prices go +10% one day and −10% the next. Overall?",
  "choices": ["Back to even", "Down 1%", "Up 1%", "Down 10%"],
  "answer": 1, "why": "1.1 × 0.9 = 0.99: volatility itself drags on compounded returns."},
 {"q": "A 2-for-1 stock split...",
  "choices": ["doubles the company's value", "halves the price and doubles the shares; market cap is unchanged", "is a dividend paid in cash", "always means the company is in trouble"],
  "answer": 1, "why": "A split just cuts the same cake into more slices."},
]},
}

# ======================================================================= M4
PRACTICE[3].append({
"title": "Practice - Quotes, Moving Averages and Trends",
"lesson": r"""
# Practice: Quotes, Moving Averages and Trends

> Hands-on companion to *Reading a Stock Quote and Ticker* and *Stock Charts and
> Basic Trends*.

You'll turn the numbers on a quote and a chart into functions:

* **Day change** in dollars and percent from the previous close.
* **52-week position**: where the price sits between the year's low (0) and high (1).
* **Relative volume**: today's volume divided by the average of recent days —
  above ~2 means unusual activity.
* **Simple moving average** of length *n*.
* **Crossovers**: days when a short moving average crosses above (*golden
  cross*) or below (*death cross*) a long one.
* **Trend** from swing points: higher highs and higher lows → uptrend; lower
  highs and lower lows → downtrend; otherwise sideways.

### Testing a rule honestly

The last function backtests a simple rule: *hold the stock only while the short
average is above the long one*. On a trending series it helps; on a choppy,
sideways series it gets whipsawed. Don't take a chart rule on faith; measure it.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement quote and chart helpers.

1. `day_change(last, prev_close)` → `(dollars, fraction)`.
2. `range_position(last, low52, high52)` → 0 at the low, 1 at the high (clamped to [0, 1]).
3. `relative_volume(today, history)` → today / mean(history).
4. `sma(prices, n)` → list the same length as `prices`, with `None` for the first `n-1` entries, then rolling means.
   It must be O(len): keep a running sum.
5. `crossovers(prices, short, long)` → list of `(index, "golden"|"death")`. A golden cross is at index `i` where both
   SMAs exist at `i-1` and `i`, `short<=long` at `i-1` and `short>long` at `i`. A death cross is the mirror image.
6. `trend(highs, lows)` → `"up"` if every high and every low is strictly greater than the previous one,
   `"down"` if every high and every low is strictly smaller, else `"sideways"`.
7. `backtest_ma(prices, short, long)` → growth of $1 when you hold the stock on day `i+1` only if the short SMA is
   above the long SMA on day `i` (otherwise cash earning 0).
""",
"starter": """
import statistics

def day_change(last, prev_close):
    raise NotImplementedError

def range_position(last, low52, high52):
    raise NotImplementedError

def relative_volume(today, history):
    raise NotImplementedError

def sma(prices, n):
    raise NotImplementedError

def crossovers(prices, short, long):
    raise NotImplementedError

def trend(highs, lows):
    raise NotImplementedError

def backtest_ma(prices, short, long):
    raise NotImplementedError
""",
"answer": """
import statistics

def day_change(last, prev_close):
    d = last - prev_close
    return d, d / prev_close

def range_position(last, low52, high52):
    if high52 == low52:
        return 0.0
    return min(1.0, max(0.0, (last - low52) / (high52 - low52)))

def relative_volume(today, history):
    return today / statistics.mean(history)

def sma(prices, n):
    out, total = [], 0.0
    for i, p in enumerate(prices):
        total += p
        if i >= n:
            total -= prices[i - n]
        out.append(total / n if i >= n - 1 else None)
    return out

def crossovers(prices, short, long):
    s, l = sma(prices, short), sma(prices, long)
    out = []
    for i in range(1, len(prices)):
        if None in (s[i - 1], l[i - 1], s[i], l[i]):
            continue
        if s[i - 1] <= l[i - 1] and s[i] > l[i]:
            out.append((i, "golden"))
        elif s[i - 1] >= l[i - 1] and s[i] < l[i]:
            out.append((i, "death"))
    return out

def trend(highs, lows):
    pairs = list(zip(highs, highs[1:])), list(zip(lows, lows[1:]))
    if all(b > a for a, b in pairs[0]) and all(b > a for a, b in pairs[1]):
        return "up"
    if all(b < a for a, b in pairs[0]) and all(b < a for a, b in pairs[1]):
        return "down"
    return "sideways"

def backtest_ma(prices, short, long):
    s, l = sma(prices, short), sma(prices, long)
    wealth = 1.0
    for i in range(len(prices) - 1):
        if s[i] is not None and l[i] is not None and s[i] > l[i]:
            wealth *= prices[i + 1] / prices[i]
    return wealth
""",
"tests": [
"""
d, f = day_change(50.0, 48.5)
assert abs(d - 1.5) < 1e-12 and abs(f - 1.5 / 48.5) < 1e-12
assert abs(range_position(50, 35, 62) - 15 / 27) < 1e-12
assert range_position(70, 35, 62) == 1.0 and range_position(30, 35, 62) == 0.0
assert relative_volume(2_000_000, [400_000, 500_000, 600_000]) == 4.0
""",
"""
assert sma([10, 11, 12, 13, 14], 3) == [None, None, 11.0, 12.0, 13.0]
import time
t0 = time.time(); sma(list(range(300000)), 200); assert time.time() - t0 < 1.0, "sma must be O(n)"
""",
"""
prices = [10] * 5 + [11, 12, 13, 14, 15] + [14, 13, 12, 11, 10, 9]
x = crossovers(prices, 2, 4)
kinds = [k for _, k in x]
assert kinds == ["golden", "death"], x
assert trend([10, 12, 14], [8, 9, 11]) == "up" and trend([14, 12, 10], [9, 8, 7]) == "down"
assert trend([10, 12, 11], [8, 9, 7]) == "sideways"
""",
"""
up = [100 * 1.01 ** i for i in range(120)]
assert backtest_ma(up, 5, 20) > 1.5                    # trend-following captures a steady trend
chop = [100 + (5 if (i // 3) % 2 else -5) for i in range(120)]
assert backtest_ma(chop, 2, 5) < 1.0                   # and gets whipsawed in a choppy, sideways market
""",
],
"hint": "sma: keep a running total; add the new price, subtract prices[i-n] once i >= n, and emit total/n from i = n-1.",
},
})

PRACTICE[3].append({
"title": "Practice - Building an Index",
"lesson": r"""
# Practice: Building an Index

> Hands-on companion to *Indexes and the Overall Market*.

### Price-weighted (Dow-style)

```text
level = Σ prices / divisor
```

When a member splits, its price drops but nothing economic happened, so the
divisor is changed to keep the level the same:

```text
new divisor = Σ new prices / old level
```

### Market-cap-weighted (S&P-style)

```text
level_t = base_level × Σ (price_t × shares) / Σ (price_0 × shares)
```

Each company's **weight** is its market cap divided by the total. A split changes
price and shares together, so nothing needs adjusting.

### Equal-weighted

Each member counts the same: the index return is the plain average of the
members' returns.

### The worked example to reproduce

A at \$100 with 1B shares rises 10%; B at \$10 with 50B shares is flat:
price-weighted +9.1%, cap-weighted +1.7%, equal-weighted +5%.

### Analogy

Three ways to compute "how the class did": average the raw scores of the
loudest students (price-weighted), weight by how many credits each student takes
(cap-weighted), or count every student equally (equal-weighted). Same class,
three different stories.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement three index methods. Stocks are dicts `{name: (price, shares)}`.

1. `price_weighted(prices, divisor)` → `sum(prices) / divisor` (`prices` is a list).
2. `adjust_divisor(new_prices, old_level)` → `sum(new_prices) / old_level`.
3. `cap_weights(stocks)` → `{name: weight}` summing to 1.
4. `cap_weighted_level(stocks_now, stocks_base, base_level=100.0)`.
5. `index_returns(before, after)` → dict with keys `"price"`, `"cap"`, `"equal"`: the one-period return under each
   method. `before` and `after` map name → `(price, shares)`, and shares are the same in both.
   Use divisor 1 for the price-weighted return.
6. `split_stock(stocks, name, n)` → a new dict with that stock's price divided by `n` and its shares multiplied by `n`.
""",
"starter": """
def price_weighted(prices, divisor):
    raise NotImplementedError

def adjust_divisor(new_prices, old_level):
    raise NotImplementedError

def cap_weights(stocks):
    raise NotImplementedError

def cap_weighted_level(stocks_now, stocks_base, base_level=100.0):
    raise NotImplementedError

def index_returns(before, after):
    raise NotImplementedError

def split_stock(stocks, name, n):
    raise NotImplementedError
""",
"answer": """
def price_weighted(prices, divisor):
    return sum(prices) / divisor

def adjust_divisor(new_prices, old_level):
    return sum(new_prices) / old_level

def _cap(stocks):
    return sum(p * s for p, s in stocks.values())

def cap_weights(stocks):
    total = _cap(stocks)
    return {k: p * s / total for k, (p, s) in stocks.items()}

def cap_weighted_level(stocks_now, stocks_base, base_level=100.0):
    return base_level * _cap(stocks_now) / _cap(stocks_base)

def index_returns(before, after):
    names = list(before)
    pw = sum(after[k][0] for k in names) / sum(before[k][0] for k in names) - 1
    cw = _cap(after) / _cap(before) - 1
    ew = sum(after[k][0] / before[k][0] - 1 for k in names) / len(names)
    return {"price": pw, "cap": cw, "equal": ew}

def split_stock(stocks, name, n):
    out = dict(stocks)
    p, s = stocks[name]
    out[name] = (p / n, s * n)
    return out
""",
"tests": [
"""
before = {"A": (100.0, 1e9), "B": (10.0, 50e9)}
after = {"A": (110.0, 1e9), "B": (10.0, 50e9)}
r = index_returns(before, after)
assert abs(r["price"] - 10 / 110) < 1e-12
assert abs(r["cap"] - 10e9 / 600e9) < 1e-12
assert abs(r["equal"] - 0.05) < 1e-12
w = cap_weights(before)
assert abs(w["A"] - 1 / 6) < 1e-12 and abs(sum(w.values()) - 1) < 1e-12
""",
"""
prices = [100.0, 50.0, 30.0]
level = price_weighted(prices, 0.5)
assert level == 360.0
new_prices = [50.0, 50.0, 30.0]                     # first stock splits 2-for-1
d2 = adjust_divisor(new_prices, level)
assert abs(price_weighted(new_prices, d2) - level) < 1e-12   # no jump on the split day
""",
"""
base = {"A": (100.0, 1e9), "B": (10.0, 50e9)}
assert cap_weighted_level(base, base) == 100.0
s = split_stock(base, "A", 4)
assert s["A"] == (25.0, 4e9) and base["A"] == (100.0, 1e9)   # original untouched
assert abs(cap_weighted_level(s, base) - 100.0) < 1e-9        # cap-weighting is unaffected by splits
now = {"A": (110.0, 1e9), "B": (11.0, 50e9)}
assert abs(cap_weighted_level(now, base) - 110.0) < 1e-9
""",
],
"hint": "Cap-weighted anything is Σ price×shares; the price-weighted return is just Σ new prices / Σ old prices − 1.",
},
})

QUIZ[3] = {
"title": "Module Quiz - Reading the Market",
"lesson": r"""
# Module Quiz: Reading the Market

Quotes, charts, moving averages and indexes.
""",
"study": {"kind": "quiz", "questions": [
 {"q": "Previous close $80, last price $76. What is the day change?",
  "choices": ["−$4, −5%", "−$4, −4%", "+$4, +5%", "−5%, −$5"],
  "answer": 0, "why": "76 − 80 = −4; −4/80 = −5%."},
 {"q": "A stock's 52-week range is $20–$60 and it trades at $50. Where is it in the range?",
  "choices": ["25%", "50%", "75%", "83%"],
  "answer": 2, "why": "(50 − 20) / (60 − 20) = 75% of the way from the low to the high."},
 {"q": "What is the main weakness of moving-average crossover signals?",
  "choices": ["They predict the future too early", "They lag and give false signals in sideways markets", "They only work on indexes", "They ignore the price"],
  "answer": 1, "why": "Averages confirm moves after they happen and get whipsawed when there's no trend."},
 {"q": "In a price-weighted index like the Dow, which member moves the index most?",
  "choices": ["The biggest company by market cap", "The stock with the highest share price", "The newest member", "They all count equally"],
  "answer": 1, "why": "Price-weighting sums share prices, so a high-priced stock dominates regardless of company size."},
 {"q": "Why can't you buy 'the S&P 500' directly?",
  "choices": ["It's only for institutions", "It's a calculated number, not a security — you buy a fund that tracks it", "It's closed to new investors", "It's illegal outside the US"],
  "answer": 1, "why": "An index is a measurement, like a thermometer reading; index funds and ETFs hold its stocks."},
]},
}

# ======================================================================= M5
PRACTICE[4].append({
"title": "Practice - Compounding, Fees and Dollar-Cost Averaging",
"lesson": r"""
# Practice: Compounding, Fees and Dollar-Cost Averaging

> Hands-on companion to *Investing vs Trading*, *Index Funds and ETFs* and
> *Managing Risk*.

### Compounding

```text
future value      = amount × (1 + r)^years
with yearly fee f = amount × (1 + r − f)^years          (a simple, common approximation)
regular saving    = Σ_{k=0}^{n−1} payment × (1 + r)^(n−k)     (paid at the start of each year)
```

### The rule of 72

Money doubles in roughly `72 / (percent return)` years: 7% → about 10 years.
You'll compare it with the exact answer `ln 2 / ln(1 + r)`.

### Trading costs compound too

If each round trip costs `c` (spread + fees as a fraction), after `k` round trips
you keep `(1 − c)^k` of your money from costs alone.

### Dollar-cost averaging

Investing a fixed amount each period buys more shares when prices are low. The
**average cost** (total spent / shares bought) is always ≤ the plain average of
the prices you bought at. (That's the harmonic-mean ≤ arithmetic-mean
inequality, if you like maths.)

### Analogy

Compounding is a snowball rolling downhill: it grows slowly at first, then
fast, and each push you skip (a fee, a withdrawal) makes it smaller forever.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement the arithmetic of long-term investing.

1. `future_value(amount, rate, years, fee=0.0)` → `amount * (1 + rate - fee) ** years`.
2. `fee_cost(amount, rate, years, fee)` → `future_value` without the fee minus `future_value` with it.
3. `doubling_time(rate)` → exact years to double, `ln 2 / ln(1+rate)`. `rule_of_72(rate)` → `72 / (rate*100)`.
4. `regular_saving(payment, rate, years)` → value after `years` of paying `payment` at the start of each year.
5. `cost_drag(cost_per_round_trip, round_trips)` → the fraction of money lost to costs, `1 - (1-c)**k`.
6. `dca(amount_per_period, prices)` → dict with `shares`, `spent`, `avg_cost`, `avg_price`.
   You may buy fractional shares.
7. `lump_sum_vs_dca(total, prices)` → `(lump_value, dca_value)` at the final price, where the lump sum buys
   everything at `prices[0]` and the DCA spreads `total` equally over all the prices.
""",
"starter": """
import math

def future_value(amount, rate, years, fee=0.0):
    raise NotImplementedError

def fee_cost(amount, rate, years, fee):
    raise NotImplementedError

def doubling_time(rate):
    raise NotImplementedError

def rule_of_72(rate):
    raise NotImplementedError

def regular_saving(payment, rate, years):
    raise NotImplementedError

def cost_drag(cost_per_round_trip, round_trips):
    raise NotImplementedError

def dca(amount_per_period, prices):
    raise NotImplementedError

def lump_sum_vs_dca(total, prices):
    raise NotImplementedError
""",
"answer": """
import math

def future_value(amount, rate, years, fee=0.0):
    return amount * (1 + rate - fee) ** years

def fee_cost(amount, rate, years, fee):
    return future_value(amount, rate, years) - future_value(amount, rate, years, fee)

def doubling_time(rate):
    return math.log(2) / math.log(1 + rate)

def rule_of_72(rate):
    return 72 / (rate * 100)

def regular_saving(payment, rate, years):
    return sum(payment * (1 + rate) ** (years - k) for k in range(years))

def cost_drag(cost_per_round_trip, round_trips):
    return 1 - (1 - cost_per_round_trip) ** round_trips

def dca(amount_per_period, prices):
    shares = sum(amount_per_period / p for p in prices)
    spent = amount_per_period * len(prices)
    return {"shares": shares, "spent": spent, "avg_cost": spent / shares,
            "avg_price": sum(prices) / len(prices)}

def lump_sum_vs_dca(total, prices):
    lump = total / prices[0] * prices[-1]
    d = dca(total / len(prices), prices)
    return lump, d["shares"] * prices[-1]
""",
"tests": [
"""
assert abs(future_value(1000, 0.07, 30) - 7612.255) < 0.01
assert abs(future_value(10000, 0.07, 30, fee=0.0005) - 75060) < 50
assert abs(future_value(10000, 0.07, 30, fee=0.01) - 57435) < 5
assert 17_000 < fee_cost(10000, 0.07, 30, 0.01) - fee_cost(10000, 0.07, 30, 0.0005) < 18_500
""",
"""
assert abs(doubling_time(0.07) - 10.24) < 0.01 and abs(rule_of_72(0.07) - 10.2857) < 1e-3
for r in (0.06, 0.08, 0.10):
    assert abs(doubling_time(r) - rule_of_72(r)) < 0.25          # the rule of thumb is close
assert abs(regular_saving(100, 0.0, 10) - 1000) < 1e-9
assert abs(regular_saving(100, 0.10, 2) - (100 * 1.1 ** 2 + 100 * 1.1)) < 1e-9
""",
"""
assert abs(cost_drag(0.002, 1) - 0.002) < 1e-12
assert abs(cost_drag(0.002, 50) - 0.0953) < 1e-3
assert abs(cost_drag(0.002, 250) - 0.394) < 1e-3
""",
"""
d = dca(100, [10, 8, 5, 8])
assert abs(d["shares"] - 55) < 1e-9 and d["spent"] == 400
assert abs(d["avg_cost"] - 400 / 55) < 1e-12 and d["avg_price"] == 7.75
import random
rng = random.Random(1)
for _ in range(200):
    ps = [rng.uniform(1, 100) for _ in range(rng.randint(2, 12))]
    x = dca(50, ps)
    assert x["avg_cost"] <= x["avg_price"] + 1e-9                  # always true
lump, dc = lump_sum_vs_dca(1000, [10, 12, 14, 16])
assert lump > dc                                                  # rising market: lump sum wins
lump, dc = lump_sum_vs_dca(1000, [10, 6, 8, 10])
assert dc > lump                                                  # dip then recovery: DCA wins
""",
],
"hint": "DCA: shares = Σ amount/price; avg_cost = spent/shares. Lump sum buys total/prices[0] shares.",
},
})

PRACTICE[4].append({
"title": "Practice - Why Diversification Works",
"lesson": r"""
# Practice: Why Diversification Works

> Hands-on companion to *Diversification and Risk*.

### The formula

For *n* equally weighted stocks, each with volatility σ, every pair having
correlation ρ:

```text
portfolio variance = σ²/n + (1 − 1/n)·ρ·σ²
portfolio vol      = √(portfolio variance)
floor as n → ∞     = σ·√ρ
```

### A simulation that shows *why*

Model each stock's yearly return as the sum of two parts:

```text
return_i = market shock (shared by all stocks) + company shock (its own)
```

Averaging many stocks averages the company shocks towards zero (they cancel),
but the market shock is the same for everyone and never cancels. That's the
whole story of systematic vs company-specific risk, and you'll see it in
numbers.

### Analogy: noisy guests at a party

Each guest chats at random (company noise); the music (market) is the same for
everyone. With many guests the random chatter blurs into a steady hum, but you
can never talk over the music. Diversification removes the chatter, not the
music.

### The worst case

With one stock, a single bankruptcy can wipe out 100%. With 50 equal holdings, a
single bankruptcy costs 2%. You'll write that too.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Quantify diversification.

1. `portfolio_vol(n, sigma, rho)` → the formula's volatility for `n` equal-weight stocks.
2. `vol_floor(sigma, rho)` → `sigma * sqrt(rho)`.
3. `stocks_needed(sigma, rho, within)` → the smallest `n` whose portfolio vol is within `within`
   (as a fraction, e.g. 0.05 = 5%) of the floor: `portfolio_vol(n) <= floor * (1 + within)`.
4. `simulate_portfolio_vol(n, years, seed, market_sd=0.15, company_sd=0.25)`. Each year, draw one market shock
   `rng.gauss(0, market_sd)` and, for each of the `n` stocks, a company shock `rng.gauss(0, company_sd)`.
   A stock's return is `market + company`, and the portfolio return is the average across stocks.
   Return the population std of the yearly portfolio returns. Use `rng = random.Random(seed)`.
5. `worst_single_loss(n)` → the fraction lost if one of `n` equal holdings goes to zero.
""",
"starter": """
import math, random, statistics

def portfolio_vol(n, sigma, rho):
    raise NotImplementedError

def vol_floor(sigma, rho):
    raise NotImplementedError

def stocks_needed(sigma, rho, within):
    raise NotImplementedError

def simulate_portfolio_vol(n, years, seed, market_sd=0.15, company_sd=0.25):
    raise NotImplementedError

def worst_single_loss(n):
    raise NotImplementedError
""",
"answer": """
import math, random, statistics

def portfolio_vol(n, sigma, rho):
    return math.sqrt(sigma ** 2 / n + (1 - 1 / n) * rho * sigma ** 2)

def vol_floor(sigma, rho):
    return sigma * math.sqrt(rho)

def stocks_needed(sigma, rho, within):
    target = vol_floor(sigma, rho) * (1 + within)
    n = 1
    while portfolio_vol(n, sigma, rho) > target:
        n += 1
    return n

def simulate_portfolio_vol(n, years, seed, market_sd=0.15, company_sd=0.25):
    rng = random.Random(seed)
    rets = []
    for _ in range(years):
        m = rng.gauss(0, market_sd)
        rets.append(sum(m + rng.gauss(0, company_sd) for _ in range(n)) / n)
    return statistics.pstdev(rets)

def worst_single_loss(n):
    return 1 / n
""",
"tests": [
"""
assert abs(portfolio_vol(1, 0.3, 0.3) - 0.3) < 1e-12
assert abs(portfolio_vol(10, 0.3, 0.3) - 0.1825) < 1e-4
assert abs(portfolio_vol(30, 0.3, 0.3) - 0.1706) < 1e-4
assert abs(vol_floor(0.3, 0.3) - 0.16432) < 1e-4
assert all(portfolio_vol(n, 0.3, 0.3) > vol_floor(0.3, 0.3) for n in (1, 10, 100, 10000))
assert abs(portfolio_vol(50, 0.3, 1.0) - 0.3) < 1e-12       # perfectly correlated: no benefit
""",
"""
n5 = stocks_needed(0.3, 0.3, 0.05)
assert portfolio_vol(n5, 0.3, 0.3) <= vol_floor(0.3, 0.3) * 1.05 < portfolio_vol(n5 - 1, 0.3, 0.3)
assert 20 <= n5 <= 30, n5
""",
"""
one = simulate_portfolio_vol(1, 4000, seed=1)
many = simulate_portfolio_vol(100, 4000, seed=1)
import math
assert abs(one - math.sqrt(0.15 ** 2 + 0.25 ** 2)) < 0.02, one     # ≈ 29%
assert abs(many - 0.15) < 0.01, many                                  # → the market's 15%: company risk is gone
assert worst_single_loss(1) == 1.0 and worst_single_loss(50) == 0.02
""",
],
"hint": "simulate: for each year draw ONE market shock shared by all n stocks, plus n independent company shocks; average them.",
},
})

QUIZ[4] = {
"title": "Module Quiz - Building a Beginner's Strategy",
"lesson": r"""
# Module Quiz: Building a Beginner's Strategy

Investing vs trading, diversification, index funds, and avoiding the classic
mistakes. This is the module that matters most for your real money.
""",
"study": {"kind": "quiz", "questions": [
 {"q": "Two funds track the same index; one charges 0.05% a year, the other 1%. Over 30 years at 7%, roughly how much less does $10,000 grow to in the expensive fund?",
  "choices": ["About $100", "About $1,700", "About $17,600", "The same — fees don't compound"],
  "answer": 2, "why": "≈ $75,000 vs ≈ $57,400: a 'small' fee compounds into a big gap."},
 {"q": "Which risk can diversification NOT remove?",
  "choices": ["One company's factory fire", "A single CEO scandal", "A recession that hits almost all stocks", "One product failing"],
  "answer": 2, "why": "Systematic (market) risk hits everything together; diversification only removes company-specific risk."},
 {"q": "You invest $200 every month regardless of price. This is called…",
  "choices": ["Market timing", "Dollar-cost averaging", "Margin trading", "Day trading"],
  "answer": 1, "why": "Fixed amounts at regular intervals buy more shares when prices are low."},
 {"q": "Roughly how long does money take to double at 8% a year?",
  "choices": ["About 4 years", "About 9 years", "About 16 years", "About 25 years"],
  "answer": 1, "why": "Rule of 72: 72 / 8 = 9 years (exactly ≈ 9.0)."},
 {"q": "What should come BEFORE investing in stocks?",
  "choices": ["Opening a margin account", "Building an emergency fund", "Finding a hot tip", "Picking the next big winner"],
  "answer": 1, "why": "A cash cushion stops you from being forced to sell investments at the worst moment."},
 {"q": "Why do most beginners do better investing than actively trading?",
  "choices": ["Trading is illegal for beginners", "Costs, taxes and competition with professionals erode trading profits", "Investing has no risk", "Prices only go up"],
  "answer": 1, "why": "Every round trip leaks money; most active traders underperform simple buy-and-hold."},
]},
}
