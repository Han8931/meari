"""Practice (Python) and quiz topics for Introduction to Economics."""

PRACTICE = {m: [] for m in range(6)}
QUIZ = {}

# ================================================================ M0 Foundations
PRACTICE[0].append({
"title": "Practice - The PPF, Opportunity Cost and Marginal Decisions",
"lesson": r"""
# Practice: The PPF, Opportunity Cost and Marginal Decisions

> Hands-on companion to *Scarcity*, *Opportunity Cost and Trade-offs* and
> *Marginal Thinking and Incentives*.

A production possibilities frontier can be stored as a list of points
`(x, y)` with x increasing and y decreasing, such as cars and wheat:

```text
[(0, 100), (20, 90), (40, 60), (50, 0)]
```

Between two points, the **opportunity cost of one more x** is
`(y_before − y_after) / (x_after − x_before)`: how much y you give up per unit
of x. If these costs keep rising, the frontier **bows outward**, which is the
law of increasing opportunity cost.

To test whether a combination is attainable, connect the points with straight
lines and compare. A point **on** the line is efficient, one **below** it is
inefficient (idle resources), and one **above** it is unattainable for now.

Two decision rules:

* **Marginal:** keep adding units while marginal benefit ≥ marginal cost.
* **Ignore sunk costs:** compare only the future benefit and future cost of
  each option. Money already spent and unrecoverable appears in every option
  equally, so it cannot change the answer.

### Analogy

A PPF is a menu with a fixed budget. The opportunity cost is what you cross off
to add a dish. Marginal thinking is deciding whether to order one more dish.
A sunk cost is the bill for the starter you already ate: it should not affect
whether you order dessert.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement PPF and marginal-decision helpers. A frontier is a list of `(x, y)` points with x increasing and y decreasing.

1. `opportunity_costs(ppf)` → a list of y given up per unit of x for each segment.
2. `increasing_cost(ppf)` → True if each segment's opportunity cost is strictly greater than the previous one.
3. `frontier_y(ppf, x)` → the frontier's y at `x`, by linear interpolation. Raise `ValueError` if x is outside the range.
4. `classify(ppf, x, y)` → `"efficient"` (within 1e-9 of the frontier), `"inefficient"` (below it) or
   `"unattainable"` (above it, or x beyond the frontier's range).
5. `units_to_buy(marginal_benefits, price)` → how many units to buy, adding units in order while MB ≥ price.
   Stop at the first unit whose MB < price.
6. `net_benefit(marginal_benefits, price, n)` → total net benefit of buying the first `n` units.
7. `should_go(future_benefit, future_cost, sunk_cost)` → True if going is better. Sunk cost must not matter.
""",
"starter": """
def opportunity_costs(ppf):
    raise NotImplementedError

def increasing_cost(ppf):
    raise NotImplementedError

def frontier_y(ppf, x):
    raise NotImplementedError

def classify(ppf, x, y):
    raise NotImplementedError

def units_to_buy(marginal_benefits, price):
    raise NotImplementedError

def net_benefit(marginal_benefits, price, n):
    raise NotImplementedError

def should_go(future_benefit, future_cost, sunk_cost):
    raise NotImplementedError
""",
"answer": """
def opportunity_costs(ppf):
    return [(y0 - y1) / (x1 - x0) for (x0, y0), (x1, y1) in zip(ppf, ppf[1:])]

def increasing_cost(ppf):
    oc = opportunity_costs(ppf)
    return all(b > a for a, b in zip(oc, oc[1:]))

def frontier_y(ppf, x):
    if x < ppf[0][0] or x > ppf[-1][0]:
        raise ValueError("x outside the frontier")
    for (x0, y0), (x1, y1) in zip(ppf, ppf[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)

def classify(ppf, x, y):
    if x < ppf[0][0] or x > ppf[-1][0]:
        return "unattainable"
    fy = frontier_y(ppf, x)
    if abs(y - fy) <= 1e-9:
        return "efficient"
    return "inefficient" if y < fy else "unattainable"

def units_to_buy(marginal_benefits, price):
    n = 0
    for mb in marginal_benefits:
        if mb < price:
            break
        n += 1
    return n

def net_benefit(marginal_benefits, price, n):
    return sum(mb - price for mb in marginal_benefits[:n])

def should_go(future_benefit, future_cost, sunk_cost):
    return future_benefit > future_cost
""",
"tests": [
"""
ppf = [(0, 100), (20, 90), (40, 60), (50, 0)]
assert opportunity_costs(ppf) == [0.5, 1.5, 6.0]
assert increasing_cost(ppf) is True
assert increasing_cost([(0, 10), (5, 5), (10, 0)]) is False          # straight line: constant cost
""",
"""
ppf = [(0, 100), (20, 90), (40, 60), (50, 0)]
assert frontier_y(ppf, 30) == 75.0 and frontier_y(ppf, 0) == 100
assert classify(ppf, 30, 75) == "efficient"
assert classify(ppf, 30, 50) == "inefficient"
assert classify(ppf, 30, 80) == "unattainable" and classify(ppf, 60, 0) == "unattainable"
try:
    frontier_y(ppf, -1)
except ValueError:
    pass
else:
    raise AssertionError("x outside the frontier must raise")
""",
"""
mb = [10, 7, 4, 2]
assert units_to_buy(mb, 5) == 2 and net_benefit(mb, 5, 2) == 7
assert net_benefit(mb, 5, 3) == 6                              # the third slice makes you worse off
assert units_to_buy([10, 3, 9], 5) == 1                        # stop at the first MB < price
assert units_to_buy(mb, 1) == 4 and units_to_buy(mb, 11) == 0
""",
"""
assert should_go(50, 20, 0) is True
assert should_go(50, 20, 1000) is True                          # sunk cost changes nothing
assert should_go(10, 30, 80) is False                           # feeling ill: stay home, even though you paid $80
""",
],
"hint": "Opportunity cost per segment = (y0 - y1) / (x1 - x0). For classify, compare y with the interpolated frontier y.",
},
})

QUIZ[0] = {
"title": "Module Quiz - Foundations of Economic Thinking",
"lesson": "# Module Quiz: Foundations of Economic Thinking\n\nScarcity, opportunity cost and marginal thinking. Work the numbers out on paper.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "You skip a $60 shift at work to attend a free concert. What is the opportunity cost of the concert?",
  "choices": ["Zero, the concert was free", "$60 plus whatever else you'd have done with that time, if worth more", "Only the travel cost", "The ticket's market value"],
  "answer": 1, "why": "Opportunity cost is the value of the best alternative given up: here at least the $60 wage."},
 {"q": "Moving along a PPF, the first 10 cars cost 5 tons of wheat and the next 10 cost 20 tons. What does this show?",
  "choices": ["Constant opportunity cost", "Increasing opportunity cost: the frontier bows outward", "The economy is inefficient", "Technology improved"],
  "answer": 1, "why": "Each extra car costs more wheat because the resources moved are less suited to cars."},
 {"q": "Slices cost $4. Your marginal benefits are 9, 6, 4, 3. How many slices should you buy?",
  "choices": ["1", "2", "3", "4"],
  "answer": 2, "why": "Buy while MB ≥ price: 9, 6 and 4 all qualify (the third breaks even); 3 does not."},
 {"q": "A half-finished project has cost $2m. Finishing it costs $1m more and will bring $800k. What should a rational firm do?",
  "choices": ["Finish, or the $2m was wasted", "Stop: the future cost exceeds the future benefit", "Spend more to recover the $2m", "It depends on the $2m"],
  "answer": 1, "why": "The $2m is sunk. Compare only future benefit ($0.8m) with future cost ($1m)."},
 {"q": "Which is a statement about SCARCITY rather than a SHORTAGE?",
  "choices": ["Concert tickets sold out at $50", "There is never enough time to do everything we want", "Rent-controlled flats have waiting lists", "Gas stations ran dry during the crisis"],
  "answer": 1, "why": "Scarcity is permanent: wants exceed resources. A shortage is a gap at a particular price."},
]},
}

# ================================================================ M1 Markets
PRACTICE[1].append({
"title": "Practice - Supply, Demand and Equilibrium",
"lesson": r"""
# Practice: Supply, Demand and Equilibrium

> Hands-on companion to *Demand*, *Supply* and *Market Equilibrium*.

We'll use **linear** curves, stored as a pair of numbers:

```text
demand:  Qd = a − b·P      stored as (a, b)
supply:  Qs = c + d·P      stored as (c, d)
equilibrium:  a − bP = c + dP   →   P* = (a − c) / (b + d)
```

Away from equilibrium, `Qd − Qs` is **excess demand** (a shortage, if
positive) or **excess supply** (a surplus, if negative).

### How a market "finds" the price

Real markets don't solve equations. Prices drift up when buyers can't find
goods and down when goods sit unsold. You'll simulate that:

```text
P_next = P + k × (Qd(P) − Qs(P))
```

With a small enough `k` this converges to `P*`, just as Adam Smith's "invisible
hand" suggests. With a larger `k` the price overshoots and swings back and
forth around `P*`. If `k` is too large, each swing is bigger than the last.
Here excess demand changes by `−(b + d)` per \$1, so the gap to `P*` is
multiplied by `1 − k(b + d)` each step. It converges only if that factor lies
between −1 and 1.

### Analogy

Think of a thermostat for prices: too many shoppers and the price warms up,
too much stock left over and it cools down, until it settles where
nobody is left wanting.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement linear supply and demand. Demand is `(a, b)` meaning `Qd = a - b*P`, and supply is `(c, d)` meaning `Qs = c + d*P`.

1. `qd(demand, p)` and `qs(supply, p)`, each clamped at 0 (no negative quantities).
2. `equilibrium(demand, supply)` → `(P*, Q*)` from the formula. Assume Q* is positive.
3. `excess_demand(demand, supply, p)` → `qd - qs` (positive means a shortage).
4. `situation(demand, supply, p)` → `"shortage"`, `"surplus"` or `"equilibrium"` (within 1e-9).
5. `shift(curve, delta)` → a new curve with its intercept moved by `delta` (positive means more at every price).
6. `adjust_price(demand, supply, p0, k, steps)` → the list of prices `[p0, p1, ..., p_steps]` using
   `p_next = p + k * excess_demand(p)`.
7. `comparative_statics(demand, supply, new_demand, new_supply)` → `(price_direction, quantity_direction)`,
   each one of `"up"`, `"down"` or `"same"` (with a 1e-9 tolerance).
""",
"starter": """
def qd(demand, p):
    raise NotImplementedError

def qs(supply, p):
    raise NotImplementedError

def equilibrium(demand, supply):
    raise NotImplementedError

def excess_demand(demand, supply, p):
    raise NotImplementedError

def situation(demand, supply, p):
    raise NotImplementedError

def shift(curve, delta):
    raise NotImplementedError

def adjust_price(demand, supply, p0, k, steps):
    raise NotImplementedError

def comparative_statics(demand, supply, new_demand, new_supply):
    raise NotImplementedError
""",
"answer": """
def qd(demand, p):
    a, b = demand
    return max(0.0, a - b * p)

def qs(supply, p):
    c, d = supply
    return max(0.0, c + d * p)

def equilibrium(demand, supply):
    (a, b), (c, d) = demand, supply
    p = (a - c) / (b + d)
    return p, a - b * p

def excess_demand(demand, supply, p):
    return qd(demand, p) - qs(supply, p)

def situation(demand, supply, p):
    e = excess_demand(demand, supply, p)
    if abs(e) <= 1e-9:
        return "equilibrium"
    return "shortage" if e > 0 else "surplus"

def shift(curve, delta):
    return (curve[0] + delta, curve[1])

def adjust_price(demand, supply, p0, k, steps):
    ps = [p0]
    for _ in range(steps):
        ps.append(ps[-1] + k * excess_demand(demand, supply, ps[-1]))
    return ps

def _dir(new, old):
    if abs(new - old) <= 1e-9:
        return "same"
    return "up" if new > old else "down"

def comparative_statics(demand, supply, new_demand, new_supply):
    p0, q0 = equilibrium(demand, supply)
    p1, q1 = equilibrium(new_demand, new_supply)
    return _dir(p1, p0), _dir(q1, q0)
""",
"tests": [
"""
D, S = (100, 2), (-20, 3)
assert qd(D, 10) == 80 and qs(S, 10) == 10 and qs(S, 5) == 0.0 and qd(D, 60) == 0.0
assert equilibrium(D, S) == (24.0, 52.0)
assert excess_demand(D, S, 20) == 20 and situation(D, S, 20) == "shortage"
assert situation(D, S, 30) == "surplus" and situation(D, S, 24) == "equilibrium"
""",
"""
D, S = (100, 2), (-20, 3)
assert shift(D, 20) == (120, 2) and equilibrium(shift(D, 20), S) == (28.0, 64.0)
assert comparative_statics(D, S, shift(D, 20), S) == ("up", "up")
assert comparative_statics(D, S, D, shift(S, 25)) == ("down", "up")
assert comparative_statics(D, S, D, shift(S, -15)) == ("up", "down")
assert comparative_statics(D, S, shift(D, 10), shift(S, 10)) == ("same", "up")
""",
"""
D, S = (100, 2), (-20, 3)
ps = adjust_price(D, S, 5.0, 0.05, 200)
assert len(ps) == 201 and abs(ps[-1] - 24) < 1e-6                 # converges to P*
osc = adjust_price(D, S, 23.0, 0.3, 30)
assert osc[1] > 24 > osc[2] and abs(osc[-1] - 24) < 1e-6           # k = 0.3: overshoots, but settles
wild = adjust_price(D, S, 23.0, 0.45, 10)
assert abs(wild[-1] - 24) > 5                                       # k = 0.45: each swing is bigger
""",
],
"hint": "Equilibrium P* = (a - c) / (b + d). For comparative statics, solve both equilibria and compare.",
},
})

PRACTICE[1].append({
"title": "Practice - Elasticity and Revenue",
"lesson": r"""
# Practice: Elasticity and Revenue

> Hands-on companion to *Elasticity of Demand and Supply*.

```text
midpoint %Δx = (x2 − x1) / ((x1 + x2) / 2)
price elasticity of demand = %ΔQ / %ΔP           (negative for normal demand)
income elasticity           = %ΔQ / %ΔIncome      (> 0 normal, < 0 inferior, > 1 luxury)
cross-price elasticity      = %ΔQ_A / %ΔP_B        (> 0 substitutes, < 0 complements)
```

Classify a price elasticity by its **absolute value**: above 1 is elastic,
below 1 inelastic, exactly 1 unit elastic.

### The tax-revenue puzzle

Why do governments tax fuel and cigarettes so heavily? Because demand is
inelastic, so a higher price cuts quantity only a little and revenue rises.
You'll check the **total revenue test** numerically: for inelastic demand,
price up means revenue up; for elastic demand, price up means revenue down.

### Analogy

Elasticity is how "jumpy" buyers are. A jumpy customer walks away at the first
price rise because there is a substitute next door. A captive one, who needs
their medicine and has no alternative, pays the higher price.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement elasticity calculations with the midpoint method.

1. `pct_change_mid(x1, x2)` → `(x2 - x1) / ((x1 + x2) / 2)`.
2. `price_elasticity(p1, q1, p2, q2)` → `%ΔQ / %ΔP` (a negative number for normal demand).
3. `classify(e)` → `"elastic"`, `"inelastic"` or `"unit elastic"` using `abs(e)` (tolerance 1e-9 for unit).
4. `revenue_change(p1, q1, p2, q2)` → `p2*q2 - p1*q1`.
5. `income_type(inc1, q1, inc2, q2)` → `"inferior"` if the income elasticity < 0, `"luxury"` if > 1, else `"necessity"`.
6. `relationship(pb1, qa1, pb2, qa2)` → `"substitutes"` if the cross elasticity > 0, `"complements"` if < 0,
   else `"unrelated"`.
7. `predict_revenue(e, price_up)` → `"up"`, `"down"` or `"same"`: the direction of revenue when the price
   rises (`price_up=True`) or falls, given the elasticity.
""",
"starter": """
def pct_change_mid(x1, x2):
    raise NotImplementedError

def price_elasticity(p1, q1, p2, q2):
    raise NotImplementedError

def classify(e):
    raise NotImplementedError

def revenue_change(p1, q1, p2, q2):
    raise NotImplementedError

def income_type(inc1, q1, inc2, q2):
    raise NotImplementedError

def relationship(pb1, qa1, pb2, qa2):
    raise NotImplementedError

def predict_revenue(e, price_up):
    raise NotImplementedError
""",
"answer": """
def pct_change_mid(x1, x2):
    return (x2 - x1) / ((x1 + x2) / 2)

def price_elasticity(p1, q1, p2, q2):
    return pct_change_mid(q1, q2) / pct_change_mid(p1, p2)

def classify(e):
    a = abs(e)
    if abs(a - 1) <= 1e-9:
        return "unit elastic"
    return "elastic" if a > 1 else "inelastic"

def revenue_change(p1, q1, p2, q2):
    return p2 * q2 - p1 * q1

def income_type(inc1, q1, inc2, q2):
    e = pct_change_mid(q1, q2) / pct_change_mid(inc1, inc2)
    if e < 0:
        return "inferior"
    return "luxury" if e > 1 else "necessity"

def relationship(pb1, qa1, pb2, qa2):
    e = pct_change_mid(qa1, qa2) / pct_change_mid(pb1, pb2)
    if e > 0:
        return "substitutes"
    if e < 0:
        return "complements"
    return "unrelated"

def predict_revenue(e, price_up):
    kind = classify(e)
    if kind == "unit elastic":
        return "same"
    up = (kind == "inelastic") == price_up
    return "up" if up else "down"
""",
"tests": [
"""
e = price_elasticity(10, 100, 12, 80)
assert abs(e - (-20 / 90) / (2 / 11)) < 1e-12 and abs(e + 1.2222) < 1e-4
assert classify(e) == "elastic" and revenue_change(10, 100, 12, 80) == -40
assert abs(price_elasticity(12, 80, 10, 100) - e) < 1e-12          # midpoint: same both ways
""",
"""
e = price_elasticity(2.0, 1000, 2.2, 970)                          # fuel: barely moves
assert classify(e) == "inelastic" and revenue_change(2.0, 1000, 2.2, 970) > 0
assert classify(-1.0) == "unit elastic"
assert predict_revenue(-0.3, True) == "up" and predict_revenue(-0.3, False) == "down"
assert predict_revenue(-2.5, True) == "down" and predict_revenue(-2.5, False) == "up"
assert predict_revenue(-1.0, True) == "same"
""",
"""
assert income_type(40_000, 10, 44_000, 8) == "inferior"            # instant noodles
assert income_type(40_000, 10, 44_000, 15) == "luxury"             # restaurant meals
assert income_type(40_000, 10, 44_000, 10.4) == "necessity"
assert relationship(3, 100, 4, 120) == "substitutes"               # tea price up → more coffee
assert relationship(3, 100, 4, 80) == "complements"                # printer ink price up → fewer printers
assert relationship(3, 100, 4, 100) == "unrelated"
""",
],
"hint": "For predict_revenue: inelastic means price and revenue move together; elastic means they move in opposite directions.",
},
})

QUIZ[1] = {
"title": "Module Quiz - How Markets Work",
"lesson": "# Module Quiz: How Markets Work\n\nDemand, supply, equilibrium and elasticity.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "Demand is Qd = 90 − 3P and supply is Qs = 10 + 2P. What is the equilibrium price?",
  "choices": ["$10", "$16", "$20", "$40"],
  "answer": 1, "why": "90 − 3P = 10 + 2P → 80 = 5P → P = 16 (and Q = 42)."},
 {"q": "A frost destroys half the orange crop. What happens in the orange juice market?",
  "choices": ["Price up, quantity up", "Price up, quantity down", "Price down, quantity down", "Price down, quantity up"],
  "answer": 1, "why": "Supply shifts left: price rises and the quantity traded falls."},
 {"q": "The price of a good rose and people bought less of it. Which statement is correct?",
  "choices": ["Demand decreased", "Quantity demanded decreased: a movement along the curve", "Supply decreased", "The demand curve shifted left"],
  "answer": 1, "why": "A change in the good's own price moves you along the demand curve; it doesn't shift it."},
 {"q": "A cinema raises ticket prices 10% and ticket sales fall 25%. What happens to revenue?",
  "choices": ["Rises: demand is inelastic", "Falls: demand is elastic", "Unchanged", "It depends on costs"],
  "answer": 1, "why": "|elasticity| ≈ 2.5 > 1: elastic, so a price rise lowers revenue (1.1 × 0.75 = 0.825)."},
 {"q": "When incomes rise, sales of bus tickets fall. Bus travel is…",
  "choices": ["a luxury good", "an inferior good", "a complement", "perfectly elastic"],
  "answer": 1, "why": "Negative income elasticity means an inferior good."},
 {"q": "At a price of $15 there is a shortage. What usually happens next?",
  "choices": ["The price falls", "The price rises toward equilibrium", "Supply shifts left", "Nothing"],
  "answer": 1, "why": "Excess demand pushes the price up until quantity demanded equals quantity supplied."},
]},
}

# ================================================================ M2 Firms
PRACTICE[2].append({
"title": "Practice - Costs, Profit and Market Power",
"lesson": r"""
# Practice: Costs, Profit and Market Power

> Hands-on companion to *Costs, Production, and Profit* and *Perfect
> Competition and Monopoly*.

### Part 1: a firm's cost table

Given a fixed cost and a list of variable costs for Q = 0, 1, 2, … you'll
compute total, average and marginal cost, then answer the price-taker's two
questions:

1. **How much?** Produce the Q with the highest profit. For the usual cost
   tables, this is where you keep adding units while MC ≤ price. When the
   first units are expensive (MC falls before it rises), stopping at the first
   MC > price would be a mistake, so compare profits directly.
2. **Produce or shut down?** In the short run, produce if revenue ≥ variable
   cost; otherwise shut down and lose only the fixed cost.

### Part 2: monopoly vs competition

Linear demand `P = a − b·Q`, constant marginal cost `c`:

```text
competition:   P = c,              Q = (a − c) / b
monopoly:      MR = a − 2bQ = c  →  Q = (a − c) / (2b),  P = (a + c) / 2
consumer surplus  = ½ × Q × (a − P)
deadweight loss   = ½ × (P_m − c) × (Q_c − Q_m)
```

You'll reproduce the lesson's numbers: a = 100, b = 1, c = 20 gives a monopoly
price of 60, monopoly quantity 40, and a deadweight loss of 800.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement a cost table and compare market structures.

1. `cost_table(fixed, variable)` → a list of dicts for Q = 0..len(variable)-1, with keys `q`, `tc`, `mc` and `atc`.
   `variable[q]` is the variable cost of producing q, and `variable[0]` is 0. `mc` and `atc` are None at q = 0.
2. `best_output(fixed, variable, price)` → the q in 0..N with the highest profit (on a tie, the larger q).
3. `profit(fixed, variable, price, q)` → `price*q - (fixed + variable[q])`.
4. `produce_or_shutdown(fixed, variable, price)` → `"produce"` if, at `best_output`, revenue ≥ variable cost;
   else `"shutdown"`.
5. `competitive(a, b, c)` and `monopoly(a, b, c)` → `(P, Q)` for demand `P = a - bQ` and constant MC `c`.
6. `welfare(a, b, c, P, Q)` → dict with `cs`, `ps` (`(P-c)*Q`) and `dwl` (relative to the competitive outcome).
""",
"starter": """
def cost_table(fixed, variable):
    raise NotImplementedError

def best_output(fixed, variable, price):
    raise NotImplementedError

def profit(fixed, variable, price, q):
    raise NotImplementedError

def produce_or_shutdown(fixed, variable, price):
    raise NotImplementedError

def competitive(a, b, c):
    raise NotImplementedError

def monopoly(a, b, c):
    raise NotImplementedError

def welfare(a, b, c, P, Q):
    raise NotImplementedError
""",
"answer": """
def cost_table(fixed, variable):
    rows = []
    for q, vc in enumerate(variable):
        tc = fixed + vc
        rows.append({"q": q, "tc": tc,
                     "mc": None if q == 0 else vc - variable[q - 1],
                     "atc": None if q == 0 else tc / q})
    return rows

def best_output(fixed, variable, price):
    best = 0
    for q in range(len(variable)):
        if profit(fixed, variable, price, q) >= profit(fixed, variable, price, best):
            best = q
    return best

def profit(fixed, variable, price, q):
    return price * q - (fixed + variable[q])

def produce_or_shutdown(fixed, variable, price):
    q = best_output(fixed, variable, price)
    return "produce" if q > 0 and price * q >= variable[q] else "shutdown"

def competitive(a, b, c):
    return c, (a - c) / b

def monopoly(a, b, c):
    q = (a - c) / (2 * b)
    return a - b * q, q

def welfare(a, b, c, P, Q):
    _, qc = competitive(a, b, c)
    return {"cs": 0.5 * Q * (a - P), "ps": (P - c) * Q, "dwl": 0.5 * (P - c) * (qc - Q)}
""",
"tests": [
"""
V = [0, 30, 50, 80, 120, 180]
t = cost_table(100, V)
assert [r["tc"] for r in t] == [100, 130, 150, 180, 220, 280]
assert [r["mc"] for r in t] == [None, 30, 20, 30, 40, 60]
assert t[4]["atc"] == 55 and t[0]["atc"] is None
""",
"""
V = [0, 30, 50, 80, 120, 180]
assert best_output(100, V, 45) == 4 and profit(100, V, 45, 4) == -40
assert produce_or_shutdown(100, V, 45) == "produce"            # a loss of 40 beats a loss of 100
assert best_output(100, V, 60) == 5 and best_output(100, V, 10) == 0
assert produce_or_shutdown(100, V, 10) == "shutdown"
V2 = [0, 60, 80, 130]                                          # an expensive first unit: MC 60, 20, 50
assert best_output(0, V2, 45) == 2                              # stopping at "MC 60 > 45" would be wrong
assert produce_or_shutdown(0, V2, 45) == "produce"
assert best_output(0, V2, 35) == 0 and produce_or_shutdown(0, V2, 35) == "shutdown"
""",
"""
assert competitive(100, 1, 20) == (20, 80)
assert monopoly(100, 1, 20) == (60, 40)
w = welfare(100, 1, 20, 60, 40)
assert w == {"cs": 800.0, "ps": 1600, "dwl": 800.0}
wc = welfare(100, 1, 20, 20, 80)
assert wc == {"cs": 3200.0, "ps": 0, "dwl": 0.0}
P, Q = monopoly(120, 2, 40)
assert (P, Q) == (80, 20) and welfare(120, 2, 40, P, Q)["dwl"] == 400
""",
],
"hint": "MC at q is variable[q] - variable[q-1]. For monopoly, set MR = a - 2bQ equal to c.",
},
})

QUIZ[2] = {
"title": "Module Quiz - Firms and Market Structures",
"lesson": "# Module Quiz: Firms and Market Structures\n\nCosts, the profit-maximising rule, and what market power does.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "A firm's total cost goes from $500 to $540 when output rises from 10 to 11 units. What is the marginal cost of the 11th unit?",
  "choices": ["$40", "$49.09", "$540", "$50"],
  "answer": 0, "why": "Marginal cost = the change in total cost = 540 − 500 = $40."},
 {"q": "At the best output, a firm's revenue is $800, variable costs are $600 and fixed costs are $500. In the short run it should…",
  "choices": ["shut down: it is losing money", "keep producing: revenue covers variable cost, so it loses $300 instead of $500", "double output", "raise its price"],
  "answer": 1, "why": "Shutting down loses the whole $500 fixed cost; producing loses only 800 − 1,100 = −$300."},
 {"q": "Demand is P = 50 − Q and MC is $10. What does a monopolist produce?",
  "choices": ["40 units at $10", "20 units at $30", "25 units at $25", "10 units at $40"],
  "answer": 1, "why": "MR = 50 − 2Q = 10 → Q = 20; P = 50 − 20 = $30."},
 {"q": "Why is a monopoly's marginal revenue below its price?",
  "choices": ["Taxes", "To sell one more unit it must lower the price on all units", "Its costs are higher", "Regulation"],
  "answer": 1, "why": "Cutting the price for the extra sale also cuts it on every unit already being sold."},
 {"q": "Your business shows $60k of accounting profit, but you gave up a $70k salary to run it. Your economic profit is…",
  "choices": ["$60k", "$130k", "−$10k", "$0"],
  "answer": 2, "why": "Economic profit subtracts implicit costs such as forgone salary: 60 − 70 = −$10k."},
]},
}

# ================================================================ M3 Macro
PRACTICE[3].append({
"title": "Practice - GDP, Inflation and Unemployment",
"lesson": r"""
# Practice: GDP, Inflation and Unemployment

> Hands-on companion to *Measuring the Economy with GDP* and *Inflation and
> Unemployment*.

These are the formulas behind most macro headlines:

```text
GDP                 = C + I + G + (X − M)
basket cost         = Σ quantity × price
price index         = 100 × cost now / cost in the base year
inflation           = index_now / index_before − 1
real growth         = (1 + nominal growth) / (1 + inflation) − 1
unemployment rate   = unemployed / (employed + unemployed)
participation rate  = labour force / working-age population
real wage change    = (1 + wage growth) / (1 + inflation) − 1
```

A common trap: "+6% minus 4%" is only **approximately** 2%. The exact
real-growth figure divides; it doesn't subtract. For small numbers the
difference is tiny, but at 50% inflation it is huge.

You'll also handle **annualizing**: a monthly change `m` corresponds to
`(1 + m)^12 − 1` a year, and a quarterly change `q` to `(1 + q)^4 − 1`.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement GDP, price-index and labour-market arithmetic. Rates are fractions (0.05 means 5%).

1. `gdp(C, I, G, X, M)`.
2. `basket_cost(quantities, prices)` — two dicts with the same keys.
3. `price_index(quantities, base_prices, prices)` → `100 * cost(prices) / cost(base_prices)`.
4. `inflation(index_before, index_now)`.
5. `real_growth(nominal, infl)` → exact. `real_wage_change(wage_growth, infl)` is the same formula.
6. `unemployment_rate(employed, unemployed)` and `participation_rate(employed, unemployed, working_age)`.
7. `annualize(rate, periods_per_year)` → `(1 + rate) ** periods_per_year - 1`.
8. `years_to_halve(infl)` → years until purchasing power halves: `ln 2 / ln(1 + infl)`.
""",
"starter": """
import math

def gdp(C, I, G, X, M):
    raise NotImplementedError

def basket_cost(quantities, prices):
    raise NotImplementedError

def price_index(quantities, base_prices, prices):
    raise NotImplementedError

def inflation(index_before, index_now):
    raise NotImplementedError

def real_growth(nominal, infl):
    raise NotImplementedError

def real_wage_change(wage_growth, infl):
    raise NotImplementedError

def unemployment_rate(employed, unemployed):
    raise NotImplementedError

def participation_rate(employed, unemployed, working_age):
    raise NotImplementedError

def annualize(rate, periods_per_year):
    raise NotImplementedError

def years_to_halve(infl):
    raise NotImplementedError
""",
"answer": """
import math

def gdp(C, I, G, X, M):
    return C + I + G + (X - M)

def basket_cost(quantities, prices):
    return sum(q * prices[k] for k, q in quantities.items())

def price_index(quantities, base_prices, prices):
    return 100 * basket_cost(quantities, prices) / basket_cost(quantities, base_prices)

def inflation(index_before, index_now):
    return index_now / index_before - 1

def real_growth(nominal, infl):
    return (1 + nominal) / (1 + infl) - 1

def real_wage_change(wage_growth, infl):
    return real_growth(wage_growth, infl)

def unemployment_rate(employed, unemployed):
    return unemployed / (employed + unemployed)

def participation_rate(employed, unemployed, working_age):
    return (employed + unemployed) / working_age

def annualize(rate, periods_per_year):
    return (1 + rate) ** periods_per_year - 1

def years_to_halve(infl):
    return math.log(2) / math.log(1 + infl)
""",
"tests": [
"""
assert gdp(700, 200, 250, 150, 200) == 1100
q = {"lunch": 10, "bus": 4}
assert basket_cost(q, {"lunch": 8, "bus": 30}) == 200
assert price_index(q, {"lunch": 8, "bus": 30}, {"lunch": 8.5, "bus": 30}) == 102.5
assert abs(inflation(100, 102.5) - 0.025) < 1e-12
""",
"""
assert abs(real_growth(0.06, 0.04) - 0.0192307) < 1e-6
assert abs(real_growth(0.60, 0.50) - 0.0666667) < 1e-6           # not 10%!
assert abs(real_wage_change(0.04, 0.031) - 0.00873) < 1e-5
assert real_wage_change(0.02, 0.031) < 0
""",
"""
assert unemployment_rate(94, 6) == 0.06
assert abs(unemployment_rate(94, 5) - 5 / 99) < 1e-12             # discouraged workers lower the rate
assert abs(participation_rate(94, 6, 160) - 0.625) < 1e-12
assert abs(annualize(0.003, 12) - 0.0366) < 1e-4 and abs(annualize(0.004, 4) - 0.0161) < 1e-4
assert abs(years_to_halve(0.07) - 10.24) < 0.01
""",
],
"hint": "Real growth divides: (1 + nominal) / (1 + inflation) - 1. The price index compares the same basket at two sets of prices.",
},
})

PRACTICE[3].append({
"title": "Practice - Multipliers, Real Rates and Public Debt",
"lesson": r"""
# Practice: Multipliers, Real Rates and Public Debt

> Hands-on companion to *Money and Monetary Policy* and *Fiscal Policy and
> Government Budgets*.

### The multiplier as a loop

Rather than trusting the formula `1 / (1 − MPC)`, you'll **simulate** the
ripples: each round, recipients spend `MPC` of what they received. Summing the
rounds converges to the formula, and the code shows why.

Leakages make it smaller. If a share `t` goes to taxes and a share `m` to
imports, only `MPC × (1 − t) − m` of each dollar is spent again at home.

### Real interest rates (Fisher)

```text
real = (1 + nominal) / (1 + inflation) − 1
```

### Debt dynamics

The debt-to-GDP ratio `d` changes each year as:

```text
d_next = d × (1 + r) / (1 + g) − primary_surplus
```

Here `r` is the interest rate on the debt, `g` nominal GDP growth, and the
primary surplus is revenue minus non-interest spending, as a share of GDP. If
`r > g`, debt snowballs unless the government runs a primary surplus. You'll
compute the surplus needed to keep the ratio **stable**:
`d × (r − g) / (1 + g)`.

### Analogy

The multiplier is a rumour passing through a crowd, where each person only
repeats part of it. Debt dynamics is a snowball, which grows with interest and
shrinks as the hill (the economy) gets bigger.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement fiscal and monetary arithmetic.

1. `multiplier(mpc)` → `1 / (1 - mpc)`.
2. `spending_rounds(initial, mpc, rounds)` → a list of each round's spending: `initial, initial*mpc, ...` (`rounds` items).
3. `total_effect(initial, mpc, rounds)` → the sum of `spending_rounds`.
4. `leaky_mpc(mpc, tax_rate, import_share)` → `mpc * (1 - tax_rate) - import_share`.
5. `real_rate(nominal, infl)` → exact Fisher.
6. `debt_path(d0, r, g, primary_surplus, years)` → a list of `years + 1` ratios starting with `d0`.
7. `stabilizing_surplus(d, r, g)` → the primary surplus that keeps `d` unchanged.
8. `next_debt(debt, deficit)` → `debt + deficit` (a surplus is a negative deficit).
""",
"starter": """
def multiplier(mpc):
    raise NotImplementedError

def spending_rounds(initial, mpc, rounds):
    raise NotImplementedError

def total_effect(initial, mpc, rounds):
    raise NotImplementedError

def leaky_mpc(mpc, tax_rate, import_share):
    raise NotImplementedError

def real_rate(nominal, infl):
    raise NotImplementedError

def debt_path(d0, r, g, primary_surplus, years):
    raise NotImplementedError

def stabilizing_surplus(d, r, g):
    raise NotImplementedError

def next_debt(debt, deficit):
    raise NotImplementedError
""",
"answer": """
def multiplier(mpc):
    return 1 / (1 - mpc)

def spending_rounds(initial, mpc, rounds):
    return [initial * mpc ** k for k in range(rounds)]

def total_effect(initial, mpc, rounds):
    return sum(spending_rounds(initial, mpc, rounds))

def leaky_mpc(mpc, tax_rate, import_share):
    return mpc * (1 - tax_rate) - import_share

def real_rate(nominal, infl):
    return (1 + nominal) / (1 + infl) - 1

def debt_path(d0, r, g, primary_surplus, years):
    path = [d0]
    for _ in range(years):
        path.append(path[-1] * (1 + r) / (1 + g) - primary_surplus)
    return path

def stabilizing_surplus(d, r, g):
    return d * (r - g) / (1 + g)

def next_debt(debt, deficit):
    return debt + deficit
""",
"tests": [
"""
assert abs(multiplier(0.8) - 5) < 1e-12
r = spending_rounds(10, 0.8, 4)
assert [round(x, 4) for x in r] == [10, 8, 6.4, 5.12]
assert abs(total_effect(10, 0.8, 200) - 50) < 1e-6                 # the loop converges to the formula
assert total_effect(10, 0.8, 5) < 50
""",
"""
m = leaky_mpc(0.8, 0.25, 0.2)
assert abs(m - 0.4) < 1e-12 and abs(multiplier(m) - 1 / 0.6) < 1e-12   # leakages shrink the multiplier
assert abs(real_rate(0.05, 0.03) - 0.0194175) < 1e-6
assert real_rate(0.05, 0.06) < 0
""",
"""
p = debt_path(1.0, 0.05, 0.02, 0.0, 1)
assert abs(p[1] - 1.0294118) < 1e-6
p = debt_path(1.0, 0.02, 0.05, 0.0, 10)
assert all(b < a for a, b in zip(p, p[1:]))                         # g > r: the ratio falls by itself
s = stabilizing_surplus(1.0, 0.05, 0.02)
q = debt_path(1.0, 0.05, 0.02, s, 20)
assert all(abs(x - 1.0) < 1e-12 for x in q)
assert next_debt(1000, 50) == 1050 and next_debt(1000, -30) == 970
""",
],
"hint": "debt_path: d = d * (1 + r) / (1 + g) - surplus, repeated. Setting d_next = d and solving gives the stabilizing surplus.",
},
})

QUIZ[3] = {
"title": "Module Quiz - The Big Picture",
"lesson": "# Module Quiz: The Big Picture: Macroeconomics\n\nGDP, inflation, unemployment, money and the budget.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "C = 600, I = 150, G = 200, exports = 100, imports = 130. What is GDP?",
  "choices": ["1,180", "920", "1,050", "1,020"],
  "answer": 3, "why": "600 + 150 + 200 + (100 − 130) = 920 + 100 = 1,020."},
 {"q": "Nominal GDP grew 8% and prices rose 5%. Real growth is about…",
  "choices": ["13%", "8%", "2.9%", "−3%"],
  "answer": 2, "why": "1.08 / 1.05 − 1 ≈ 2.86%."},
 {"q": "1 million unemployed people stop looking for work. What happens to the unemployment rate?",
  "choices": ["It rises", "It falls, though nobody found a job", "Unchanged", "It doubles"],
  "answer": 1, "why": "They leave the labour force, so the rate falls; check the participation rate too."},
 {"q": "Your savings earn 4% while inflation is 6%. Your real return is about…",
  "choices": ["+10%", "+2%", "−2%", "0%"],
  "answer": 2, "why": "1.04 / 1.06 − 1 ≈ −1.9%: you lose purchasing power."},
 {"q": "If people spend 75% of each extra dollar (and nothing leaks), the spending multiplier is…",
  "choices": ["0.75", "1.33", "4", "7.5"],
  "answer": 2, "why": "1 / (1 − 0.75) = 4."},
 {"q": "Debt is 90% of GDP, the interest rate is 3% and nominal growth is 5%, with a balanced primary budget. Over time the ratio…",
  "choices": ["rises", "falls", "stays exactly 90%", "jumps to 100%"],
  "answer": 1, "why": "With g > r, the denominator grows faster than the debt: d × 1.03/1.05 < d."},
]},
}

# ================================================================ M4 Real world
PRACTICE[4].append({
"title": "Practice - Externalities and Comparative Advantage",
"lesson": r"""
# Practice: Externalities and Comparative Advantage

> Hands-on companion to *Market Failures and Externalities* and *Comparative
> Advantage and International Trade*.

### Part 1: pricing pollution

Demand `P = a − b·Q`, private marginal cost `c` (constant), and an external
cost `e` per unit:

```text
market:     a − bQ = c        →  Q_m = (a − c) / b
optimal:    a − bQ = c + e    →  Q_o = (a − c − e) / b
deadweight loss of over-production = ½ × e × (Q_m − Q_o)
Pigouvian tax = e
```

For a **positive** externality (say a benefit `e` per vaccination), the market
under-produces, and a subsidy of `e` fixes it. You'll handle both with a signed
`e`.

### Part 2: who should make what?

Given output per hour for two countries and two goods, the opportunity cost of
good 1 is `out2 / out1` units of good 2. The country with the **lower**
opportunity cost of a good should specialize in it. A trade price (in good 2
per unit of good 1) benefits **both** sides only if it lies strictly between
the two countries' opportunity costs.

You'll also compute the **gains from trade**: total output when each country
specializes, compared with each splitting its hours evenly.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement externality and trade calculations.

1. `market_q(a, b, c)` and `optimal_q(a, b, c, e)` for demand `P = a - bQ`, constant MC `c`, external cost `e`
   (a negative `e` is an external benefit).
2. `externality_dwl(a, b, c, e)` → `0.5 * abs(e) * abs(market_q - optimal_q)`.
3. `pigouvian(e)` → `("tax", e)` if `e > 0`, `("subsidy", -e)` if `e < 0`, else `("none", 0)`.
4. `opportunity_cost(out1, out2)` → units of good 2 given up per unit of good 1.
5. `specialize(country_a, country_b)` — each is `(out1, out2)` per hour. Return `(good_for_a, good_for_b)`,
   each 1 or 2, by comparative advantage in good 1 (the lower opportunity cost of good 1 makes good 1).
   Assume the costs differ.
6. `mutually_beneficial(price, country_a, country_b)` → True if `price` (good 2 per good 1) lies strictly
   between the two opportunity costs of good 1.
7. `gains_from_trade(country_a, country_b, hours)` → `(before, after)`, each a tuple `(total_good1, total_good2)`.
   "before" has each country splitting `hours` evenly between the goods. "after" has each country spend all
   its hours on its comparative-advantage good.
""",
"starter": """
def market_q(a, b, c):
    raise NotImplementedError

def optimal_q(a, b, c, e):
    raise NotImplementedError

def externality_dwl(a, b, c, e):
    raise NotImplementedError

def pigouvian(e):
    raise NotImplementedError

def opportunity_cost(out1, out2):
    raise NotImplementedError

def specialize(country_a, country_b):
    raise NotImplementedError

def mutually_beneficial(price, country_a, country_b):
    raise NotImplementedError

def gains_from_trade(country_a, country_b, hours):
    raise NotImplementedError
""",
"answer": """
def market_q(a, b, c):
    return (a - c) / b

def optimal_q(a, b, c, e):
    return (a - c - e) / b

def externality_dwl(a, b, c, e):
    return 0.5 * abs(e) * abs(market_q(a, b, c) - optimal_q(a, b, c, e))

def pigouvian(e):
    if e > 0:
        return ("tax", e)
    if e < 0:
        return ("subsidy", -e)
    return ("none", 0)

def opportunity_cost(out1, out2):
    return out2 / out1

def specialize(country_a, country_b):
    if opportunity_cost(*country_a) < opportunity_cost(*country_b):
        return 1, 2
    return 2, 1

def mutually_beneficial(price, country_a, country_b):
    lo, hi = sorted([opportunity_cost(*country_a), opportunity_cost(*country_b)])
    return lo < price < hi

def gains_from_trade(country_a, country_b, hours):
    h = hours / 2
    before = (h * (country_a[0] + country_b[0]), h * (country_a[1] + country_b[1]))
    ga, gb = specialize(country_a, country_b)
    g1 = (hours * country_a[0] if ga == 1 else 0) + (hours * country_b[0] if gb == 1 else 0)
    g2 = (hours * country_a[1] if ga == 2 else 0) + (hours * country_b[1] if gb == 2 else 0)
    return before, (g1, g2)
""",
"tests": [
"""
assert market_q(100, 1, 20) == 80 and optimal_q(100, 1, 20, 20) == 60
assert externality_dwl(100, 1, 20, 20) == 200
assert pigouvian(20) == ("tax", 20) and pigouvian(-15) == ("subsidy", 15) and pigouvian(0) == ("none", 0)
assert optimal_q(100, 1, 20, -10) == 90                            # positive externality: market makes too little
""",
"""
A, B = (6, 3), (1, 2)                                              # (chips, shirts) per hour
assert opportunity_cost(*A) == 0.5 and opportunity_cost(*B) == 2.0   # shirts given up per chip
assert specialize(A, B) == (1, 2)                                   # A: chips, B: shirts
assert mutually_beneficial(1.0, A, B) and not mutually_beneficial(3.0, A, B)
assert not mutually_beneficial(0.5, A, B)                          # at the boundary nobody gains
assert specialize(B, A) == (2, 1)
""",
"""
A, B = (6, 3), (1, 2)
before, after = gains_from_trade(A, B, 10)
assert before == (35.0, 25.0) and after == (60, 20)
B2 = (1, 4)
before, after = gains_from_trade(A, B2, 10)
assert after[0] > before[0] and after[1] > before[1]               # here specializing yields more of BOTH goods
""",
],
"hint": "Opportunity cost of good 1 = out2 / out1. Lower opportunity cost of good 1 means specialize in good 1.",
},
})

QUIZ[4] = {
"title": "Module Quiz - Economics in the Real World",
"lesson": "# Module Quiz: Economics in the Real World\n\nExternalities, public goods and the gains from trade.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "A factory's pollution causes $15 of damage per unit produced. What is the efficient (Pigouvian) tax?",
  "choices": ["$0, let the market decide", "$15 per unit", "Ban production", "$30 per unit"],
  "answer": 1, "why": "A tax equal to the external cost makes producers face the full social cost."},
 {"q": "Why do free markets tend to under-provide street lighting?",
  "choices": ["It is too expensive", "It is non-excludable and non-rival, so people free-ride", "Demand is elastic", "Governments ban it"],
  "answer": 1, "why": "Public goods can't exclude non-payers, so each person hopes others will pay."},
 {"q": "Country A makes 10 phones or 5 tables per hour; B makes 2 phones or 4 tables. Who should make tables?",
  "choices": ["A, it's better at everything", "B: its opportunity cost of a table is 0.5 phones vs A's 2", "Neither", "Both equally"],
  "answer": 1, "why": "Comparative advantage depends on opportunity cost, not on absolute productivity."},
 {"q": "In that example, which trade price benefits both countries?",
  "choices": ["3 phones per table", "1 phone per table", "0.25 phones per table", "5 phones per table"],
  "answer": 1, "why": "It must lie between the opportunity costs of a table: 0.5 (B) and 2 (A)."},
 {"q": "Vaccinations protect others as well as the person vaccinated. Without policy the market will…",
  "choices": ["over-produce them", "under-produce them; a subsidy can help", "produce exactly the right amount", "stop producing them"],
  "answer": 1, "why": "A positive externality means social benefit > private benefit, so too little is produced."},
]},
}

# ================================================================ M5 News
PRACTICE[5].append({
"title": "Practice - The Numbers Behind the Headlines",
"lesson": r"""
# Practice: The Numbers Behind the Headlines

> Hands-on companion to the whole *Reading the Economic News* module, including
> the Korean-market lessons.

Most headlines hide a small calculation. You'll write each one once, so you
can do them in your head next time:

| Headline | Calculation |
|---|---|
| "Fed raises rates 25 bp" | bp → percentage points; the new mortgage payment |
| "Economy grew 0.4% last quarter" | annualize; was there a technical recession? |
| "Unemployment ticks up" | the Sahm-rule check |
| "Yield curve inverts" | 10-year minus 2-year spread < 0 |
| "Won falls to 1,400" | % change of the won vs % change of the dollar |
| "KOSPI +10% this year" | a dollar-based investor's return after the won moved |
| "Exports rebound" | won revenue of dollar sales at a new exchange rate |

### The mortgage formula

```text
payment = L × r / (1 − (1 + r)^−n)      r = annual rate / 12, n = months
```

### The Sahm rule (simplified)

Take the 3-month moving average of the unemployment rate. If its latest value
is at least **0.5 percentage points** above the **lowest** 3-month average of
the previous 12 months, the rule is triggered.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement headline arithmetic. Rates are in PERCENT here, as headlines print them (4.5 means 4.5%).

1. `bp_to_pct(bp)` → percentage points (25 → 0.25).
2. `mortgage_payment(loan, annual_pct, years)` → monthly payment. Handle `annual_pct == 0` (loan / months).
3. `annualize_quarterly(q_pct)` → annualized percent: `((1 + q/100)**4 - 1) * 100`.
4. `technical_recession(growth_pcts)` → True if any two consecutive quarters are both negative.
5. `sahm_triggered(unemployment)` → for a monthly list of unemployment rates, compute 3-month averages (from the
   third month on). Return True if the latest average is ≥ 0.5 above the minimum of the previous 12 averages
   (or as many as exist, at least 1). Return False if there are fewer than 2 averages.
6. `curve_inverted(y10, y2)` → True if `y10 - y2 < 0`.
7. `fx_moves(old, new)` → `(dollar_pct, won_pct)` for a won-per-dollar rate moving from `old` to `new`.
8. `dollar_return(local_return_pct, old_rate, new_rate)` → the percent return in dollars of a won asset.
9. `won_revenue(usd, rate)` → `usd * rate`.
""",
"starter": """
def bp_to_pct(bp):
    raise NotImplementedError

def mortgage_payment(loan, annual_pct, years):
    raise NotImplementedError

def annualize_quarterly(q_pct):
    raise NotImplementedError

def technical_recession(growth_pcts):
    raise NotImplementedError

def sahm_triggered(unemployment):
    raise NotImplementedError

def curve_inverted(y10, y2):
    raise NotImplementedError

def fx_moves(old, new):
    raise NotImplementedError

def dollar_return(local_return_pct, old_rate, new_rate):
    raise NotImplementedError

def won_revenue(usd, rate):
    raise NotImplementedError
""",
"answer": """
def bp_to_pct(bp):
    return bp / 100

def mortgage_payment(loan, annual_pct, years):
    n = years * 12
    r = annual_pct / 100 / 12
    if r == 0:
        return loan / n
    return loan * r / (1 - (1 + r) ** -n)

def annualize_quarterly(q_pct):
    return ((1 + q_pct / 100) ** 4 - 1) * 100

def technical_recession(growth_pcts):
    return any(a < 0 and b < 0 for a, b in zip(growth_pcts, growth_pcts[1:]))

def sahm_triggered(unemployment):
    avgs = [sum(unemployment[i - 2:i + 1]) / 3 for i in range(2, len(unemployment))]
    if len(avgs) < 2:
        return False
    prev = avgs[-13:-1]
    return avgs[-1] - min(prev) >= 0.5 - 1e-9

def curve_inverted(y10, y2):
    return y10 - y2 < 0

def fx_moves(old, new):
    return (new / old - 1) * 100, (old / new - 1) * 100

def dollar_return(local_return_pct, old_rate, new_rate):
    return ((1 + local_return_pct / 100) * old_rate / new_rate - 1) * 100

def won_revenue(usd, rate):
    return usd * rate
""",
"tests": [
"""
assert bp_to_pct(25) == 0.25 and bp_to_pct(50) == 0.5
a, b = mortgage_payment(300_000, 6.0, 30), mortgage_payment(300_000, 6.25, 30)
assert abs(a - 1798.65) < 0.01 and abs(b - 1847.15) < 0.01
assert mortgage_payment(120_000, 0, 10) == 1000
""",
"""
assert abs(annualize_quarterly(0.4) - 1.6096) < 1e-3
assert technical_recession([0.5, -0.1, 0.2, -0.3]) is False
assert technical_recession([0.5, -0.1, -0.2, 0.3]) is True
assert curve_inverted(4.0, 4.5) and not curve_inverted(4.5, 4.0)
""",
"""
calm = [4.0] * 15
assert sahm_triggered(calm) is False
rising = [3.5] * 12 + [3.8, 4.0, 4.3]
assert sahm_triggered(rising) is True                              # latest avg 4.033 vs low 3.5
assert sahm_triggered([3.5] * 12 + [3.6, 3.7, 3.8]) is False       # +0.2: not yet
assert sahm_triggered([4.0, 4.1, 4.2]) is False                     # only one average
""",
"""
d, w = fx_moves(1300, 1400)
assert abs(d - 7.6923) < 1e-3 and abs(w + 7.1429) < 1e-3
assert abs(dollar_return(10, 1300, 1400) - 2.1429) < 1e-3
assert won_revenue(1_000_000, 1400) - won_revenue(1_000_000, 1300) == 100_000_000
""",
],
"hint": "Sahm: build the list of 3-month averages; compare the last one with min(avgs[-13:-1]).",
},
})
