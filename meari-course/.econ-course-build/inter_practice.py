"""Practice (Python) and quiz topics for Economics (Intermediate)."""

PRACTICE = {m: [] for m in range(4)}
QUIZ = {}

# ======================================================= M0 Micro & market power
PRACTICE[0].append({
"title": "Practice - Utility Maximization",
"lesson": r"""
# Practice: Utility Maximization

> Hands-on companion to *Utility, Indifference Curves, and Consumer Choice*.

You'll solve the consumer's problem two ways and check that they agree.

**1. Brute force.** Try every affordable bundle on a grid and keep the one with
the highest utility. It is slow but needs no theory.

**2. Theory.** For Cobb-Douglas utility `U = x^a · y^(1−a)`, the optimum spends
the share `a` of income on x:

```text
x* = a·I / px         y* = (1 − a)·I / py
```

At the optimum the **marginal utility per dollar** is equal for both goods,
which is the same as `MRS = px / py`:

```text
MUx = a · U / x       MUy = (1 − a) · U / y       MRS = MUx / MUy
```

You'll also trace a **demand curve** (x* at several prices) and split a price
change into substitution and income effects, using the Slutsky
compensation: give the consumer just enough extra income to afford the **old**
bundle at the new prices.

### Analogy

Brute force is tasting every dish on the menu. Theory is knowing that you
always spend half your budget on starters. Both should lead to the same dinner.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement a Cobb-Douglas consumer with `U = x**a * y**(1-a)` and 0 < a < 1.

1. `utility(x, y, a)`.
2. `optimum(a, income, px, py)` → `(x*, y*)` from the formula.
3. `grid_optimum(a, income, px, py, step)` → the best `(x, y)` among bundles that spend all income, trying
   `x = 0, step, 2*step, ...` up to `income/px` with `y = (income - px*x)/py`.
4. `mu_per_dollar(x, y, a, px, py)` → `(MUx/px, MUy/py)`, with `MUx = a*U/x` and `MUy = (1-a)*U/y`.
5. `demand_curve(a, income, prices)` → the list of x* for each px in `prices`.
6. `slutsky(a, income, px_old, px_new, py)` → `(substitution, income_effect)` changes in x. Compensated income
   `= income + (px_new - px_old) * x_old`. Substitution = x at the new price with compensated income − x_old.
   Income effect = x at the new price with the original income − x at the new price with compensated income.
""",
"starter": """
def utility(x, y, a):
    raise NotImplementedError

def optimum(a, income, px, py):
    raise NotImplementedError

def grid_optimum(a, income, px, py, step):
    raise NotImplementedError

def mu_per_dollar(x, y, a, px, py):
    raise NotImplementedError

def demand_curve(a, income, prices):
    raise NotImplementedError

def slutsky(a, income, px_old, px_new, py):
    raise NotImplementedError
""",
"answer": """
def utility(x, y, a):
    return x ** a * y ** (1 - a)

def optimum(a, income, px, py):
    return a * income / px, (1 - a) * income / py

def grid_optimum(a, income, px, py, step):
    best, x = None, 0.0
    while px * x <= income + 1e-12:
        y = max(0.0, (income - px * x) / py)
        u = utility(x, y, a)
        if best is None or u > best[0]:
            best = (u, x, y)
        x += step
    return best[1], best[2]

def mu_per_dollar(x, y, a, px, py):
    u = utility(x, y, a)
    return a * u / x / px, (1 - a) * u / y / py

def demand_curve(a, income, prices):
    return [optimum(a, income, p, 1)[0] for p in prices]

def slutsky(a, income, px_old, px_new, py):
    x_old = optimum(a, income, px_old, py)[0]
    comp = income + (px_new - px_old) * x_old
    x_comp = optimum(a, comp, px_new, py)[0]
    x_new = optimum(a, income, px_new, py)[0]
    return x_comp - x_old, x_new - x_comp
""",
"tests": [
"""
assert optimum(0.5, 100, 2, 5) == (25.0, 10.0)
x, y = grid_optimum(0.5, 100, 2, 5, 0.25)
assert abs(x - 25) <= 0.25 and abs(2 * x + 5 * y - 100) < 1e-9
a, b = mu_per_dollar(25, 10, 0.5, 2, 5)
assert abs(a - b) < 1e-12 and abs(a - 0.158113883) < 1e-8
a, b = mu_per_dollar(30, 8, 0.5, 2, 5)
assert a < b                                             # too much x: move a dollar to y
""",
"""
d = demand_curve(0.3, 120, [1, 2, 3, 4])
assert d == [36.0, 18.0, 12.0, 9.0]                     # downward sloping
assert all(b < a for a, b in zip(d, d[1:]))
assert abs(utility(4, 9, 0.5) - 6) < 1e-12
""",
"""
s, i = slutsky(0.5, 100, 2, 4, 5)
x_old, x_new = 25.0, 12.5
assert abs((s + i) - (x_new - x_old)) < 1e-12            # the two effects add up to the total change
assert s < 0 and i < 0                                    # a normal good: both effects lower x
assert abs(s + 6.25) < 1e-12 and abs(i + 6.25) < 1e-12
""",
],
"hint": "Cobb-Douglas spends the fraction a of income on x: x* = a·I/px. For Slutsky, first compute x_old, then the compensated income.",
},
})

PRACTICE[0].append({
"title": "Practice - Surplus, Taxes and Price Controls",
"lesson": r"""
# Practice: Surplus, Taxes and Price Controls

> Hands-on companion to *Consumer and Producer Surplus* and *Price Controls,
> Taxes, and Deadweight Loss*.

Inverse linear curves:

```text
demand:  P = a − b·Q          supply:  P = c + d·Q
equilibrium:  Q* = (a − c) / (b + d)
CS = ½·Q·(a − P_buyer)        PS = ½·Q·(P_seller − c)
```

### A per-unit tax `t`

```text
a − bQ = c + dQ + t   →   Q_t = (a − c − t) / (b + d)
buyers pay  P_b = a − b·Q_t     sellers keep  P_s = P_b − t
revenue = t·Q_t                 DWL = ½·t·(Q* − Q_t)
buyers' share of the burden = (P_b − P*) / t = b / (b + d)
```

The **steeper** (more inelastic) side bears more of the tax, whoever legally
pays it.

### A binding price ceiling `p̄ < P*`

Quantity traded is what sellers supply at p̄. The shortage is demand minus
supply at p̄. The DWL is the triangle between the curves from the traded
quantity to Q*.

### Analogy

The tax is a wedge hammered between buyers and sellers. The harder side (the
one that can't easily walk away) gets squeezed more.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Use inverse linear demand `P = a - b*Q` and supply `P = c + d*Q`.

1. `equilibrium(a, b, c, d)` → `(Q*, P*)`.
2. `surplus(a, b, c, d)` → `(cs, ps)` at equilibrium.
3. `tax_outcome(a, b, c, d, t)` → dict with `q`, `buyer_price`, `seller_price`, `revenue`, `dwl` and `buyer_share`.
4. `ceiling_outcome(a, b, c, d, cap)` → dict with `q`, `shortage` and `dwl`. If `cap >= P*` the ceiling doesn't bind:
   return the equilibrium q, a shortage of 0 and a dwl of 0. Otherwise use the quantity supplied at the cap.
5. `dwl_ratio(a, b, c, d, t)` → `dwl(2t) / dwl(t)`. It should be 4 for linear curves.
""",
"starter": """
def equilibrium(a, b, c, d):
    raise NotImplementedError

def surplus(a, b, c, d):
    raise NotImplementedError

def tax_outcome(a, b, c, d, t):
    raise NotImplementedError

def ceiling_outcome(a, b, c, d, cap):
    raise NotImplementedError

def dwl_ratio(a, b, c, d, t):
    raise NotImplementedError
""",
"answer": """
def equilibrium(a, b, c, d):
    q = (a - c) / (b + d)
    return q, a - b * q

def surplus(a, b, c, d):
    q, p = equilibrium(a, b, c, d)
    return 0.5 * q * (a - p), 0.5 * q * (p - c)

def tax_outcome(a, b, c, d, t):
    q0, p0 = equilibrium(a, b, c, d)
    q = (a - c - t) / (b + d)
    pb = a - b * q
    return {"q": q, "buyer_price": pb, "seller_price": pb - t, "revenue": t * q,
            "dwl": 0.5 * t * (q0 - q), "buyer_share": (pb - p0) / t}

def ceiling_outcome(a, b, c, d, cap):
    q0, p0 = equilibrium(a, b, c, d)
    if cap >= p0:
        return {"q": q0, "shortage": 0.0, "dwl": 0.0}
    qs = (cap - c) / d
    qd = (a - cap) / b
    gap = (a - b * qs) - (c + d * qs)
    return {"q": qs, "shortage": qd - qs, "dwl": 0.5 * gap * (q0 - qs)}

def dwl_ratio(a, b, c, d, t):
    return tax_outcome(a, b, c, d, 2 * t)["dwl"] / tax_outcome(a, b, c, d, t)["dwl"]
""",
"tests": [
"""
assert equilibrium(100, 1, 20, 1) == (40.0, 60.0)
assert surplus(100, 1, 20, 1) == (800.0, 800.0)
r = tax_outcome(100, 1, 20, 1, 10)
assert r == {"q": 35.0, "buyer_price": 65.0, "seller_price": 55.0, "revenue": 350.0, "dwl": 25.0, "buyer_share": 0.5}
""",
"""
r = tax_outcome(100, 3, 20, 1, 8)                       # steep (inelastic) demand
assert abs(r["buyer_share"] - 0.75) < 1e-12             # b / (b + d): buyers bear 3/4
r2 = tax_outcome(100, 1, 20, 3, 8)                       # steep supply: sellers bear more
assert abs(r2["buyer_share"] - 0.25) < 1e-12
assert abs(dwl_ratio(100, 1, 20, 1, 5) - 4) < 1e-12
""",
"""
c = ceiling_outcome(100, 1, 20, 1, 50)
assert c == {"q": 30.0, "shortage": 20.0, "dwl": 100.0}
assert ceiling_outcome(100, 1, 20, 1, 70) == {"q": 40.0, "shortage": 0.0, "dwl": 0.0}
""",
],
"hint": "With a tax: a - bQ = c + dQ + t. Buyers' share of the burden = (P_buyer - P*) / t.",
},
})

PRACTICE[0].append({
"title": "Practice - Game Theory and a Strategy Tournament",
"lesson": r"""
# Practice: Game Theory and a Strategy Tournament

> Hands-on companion to *Game Theory and Strategic Behavior* and *Monopolistic
> Competition and Oligopoly*.

A two-player game is a dict mapping `(row_action, col_action)` to
`(row_payoff, col_payoff)`:

```python
PD = {("C", "C"): (3, 3), ("C", "D"): (0, 5),
      ("D", "C"): (5, 0), ("D", "D"): (1, 1)}
```

* A **best response** to an opponent's action is the action that pays you the
  most against it.
* A **pure-strategy Nash equilibrium** is a cell where each player's action is a
  best response to the other's.
* A **dominant strategy** is a best response to *every* opponent action.

### The repeated game

Strategies are functions `strategy(my_history, their_history) -> "C" or "D"`:

* **always_defect** and **always_cooperate**
* **tit_for_tat**: cooperate first, then copy the opponent's last move
* **grim**: cooperate until the opponent defects once, then defect forever

You'll run a round-robin tournament, in the spirit of Robert Axelrod's
famous experiments, and see that being "nice but retaliatory" scores well.

### Concentration, too

The same module measures market power with the **HHI**. You'll write it and the
change it shows when two firms merge.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement game-theory helpers and a repeated prisoner's dilemma.

1. `best_responses(game, player, opp_action)` → the set of actions maximizing `player`'s payoff (player 0 = row,
   1 = column) given the opponent's action.
2. `nash_equilibria(game)` → a sorted list of `(row, col)` cells where both actions are mutual best responses.
3. `dominant_strategy(game, player)` → the action that is a best response to every opponent action, or None.
4. Strategies `always_defect`, `always_cooperate`, `tit_for_tat` and `grim`, each `(mine, theirs) -> "C"|"D"`.
5. `play(s1, s2, game, rounds)` → `(total1, total2)`.
6. `tournament(strategies, game, rounds)` → `{name: total score}`. Every pair of distinct names plays once;
   add each side's score to its total. Self-play is not included.
7. `hhi(shares)` → the sum of squared percentage shares. `merger_delta(s1, s2)` → `2*s1*s2`.
""",
"starter": """
def best_responses(game, player, opp_action):
    raise NotImplementedError

def nash_equilibria(game):
    raise NotImplementedError

def dominant_strategy(game, player):
    raise NotImplementedError

def always_defect(mine, theirs):
    raise NotImplementedError

def always_cooperate(mine, theirs):
    raise NotImplementedError

def tit_for_tat(mine, theirs):
    raise NotImplementedError

def grim(mine, theirs):
    raise NotImplementedError

def play(s1, s2, game, rounds):
    raise NotImplementedError

def tournament(strategies, game, rounds):
    raise NotImplementedError

def hhi(shares):
    raise NotImplementedError

def merger_delta(s1, s2):
    raise NotImplementedError
""",
"answer": """
from itertools import combinations

def _actions(game, player):
    return sorted({cell[player] for cell in game})

def _payoff(game, player, mine, theirs):
    cell = (mine, theirs) if player == 0 else (theirs, mine)
    return game[cell][player]

def best_responses(game, player, opp_action):
    acts = _actions(game, player)
    best = max(_payoff(game, player, a, opp_action) for a in acts)
    return {a for a in acts if _payoff(game, player, a, opp_action) == best}

def nash_equilibria(game):
    return sorted((r, c) for r, c in game
                  if r in best_responses(game, 0, c) and c in best_responses(game, 1, r))

def dominant_strategy(game, player):
    for a in _actions(game, player):
        if all(a in best_responses(game, player, o) for o in _actions(game, 1 - player)):
            return a
    return None

def always_defect(mine, theirs):
    return "D"

def always_cooperate(mine, theirs):
    return "C"

def tit_for_tat(mine, theirs):
    return theirs[-1] if theirs else "C"

def grim(mine, theirs):
    return "D" if "D" in theirs else "C"

def play(s1, s2, game, rounds):
    h1, h2, t1, t2 = [], [], 0, 0
    for _ in range(rounds):
        a, b = s1(h1, h2), s2(h2, h1)
        p1, p2 = game[(a, b)]
        t1, t2 = t1 + p1, t2 + p2
        h1.append(a)
        h2.append(b)
    return t1, t2

def tournament(strategies, game, rounds):
    scores = {name: 0 for name in strategies}
    for n1, n2 in combinations(strategies, 2):
        a, b = play(strategies[n1], strategies[n2], game, rounds)
        scores[n1] += a
        scores[n2] += b
    return scores

def hhi(shares):
    return sum(s * s for s in shares)

def merger_delta(s1, s2):
    return 2 * s1 * s2
""",
"tests": [
"""
PD = {("C", "C"): (3, 3), ("C", "D"): (0, 5), ("D", "C"): (5, 0), ("D", "D"): (1, 1)}
assert best_responses(PD, 0, "C") == {"D"} and best_responses(PD, 1, "D") == {"D"}
assert nash_equilibria(PD) == [("D", "D")]
assert dominant_strategy(PD, 0) == "D" and dominant_strategy(PD, 1) == "D"
""",
"""
# coordination game: two equilibria, no dominant strategy
G = {("A", "A"): (2, 2), ("A", "B"): (0, 0), ("B", "A"): (0, 0), ("B", "B"): (1, 1)}
assert nash_equilibria(G) == [("A", "A"), ("B", "B")] and dominant_strategy(G, 0) is None
# matching pennies: no pure equilibrium
M = {("H", "H"): (1, -1), ("H", "T"): (-1, 1), ("T", "H"): (-1, 1), ("T", "T"): (1, -1)}
assert nash_equilibria(M) == []
""",
"""
PD = {("C", "C"): (3, 3), ("C", "D"): (0, 5), ("D", "C"): (5, 0), ("D", "D"): (1, 1)}
assert play(tit_for_tat, tit_for_tat, PD, 10) == (30, 30)
assert play(tit_for_tat, always_defect, PD, 10) == (9, 14)
assert play(always_defect, always_defect, PD, 10) == (10, 10)
assert play(grim, always_cooperate, PD, 5) == (15, 15)
s = tournament({"tft": tit_for_tat, "grim": grim, "alld": always_defect,
                "allc": always_cooperate, "tft2": tit_for_tat}, PD, 20)
assert max(s, key=s.get) in ("tft", "grim", "tft2") and s["alld"] < s["tft"], s
""",
"""
assert hhi([40, 30, 20, 10]) == 3000 and hhi([40, 30, 30]) == 3400
assert merger_delta(20, 10) == 400 and hhi([100]) == 10000
""",
],
"hint": "A cell (r, c) is a Nash equilibrium if r is in best_responses(game, 0, c) and c is in best_responses(game, 1, r).",
},
})

PRACTICE[0].append({
"title": "Practice - Labor Demand and Monopsony",
"lesson": r"""
# Practice: Labor Demand and Monopsony

> Hands-on companion to *Labor Markets and Wage Determination*.

### Competitive hiring

A firm selling at price `P` hires workers while each one's **marginal revenue
product** is at least the wage:

```text
MRP_n = MP_n × P
```

### Monopsony

A single employer faces an upward-sloping labour supply curve `w(L) = e + f·L`.
To hire one more worker it must raise everyone's wage, so its **marginal
cost of labour** is:

```text
MCL = d(w·L)/dL = e + 2f·L
```

With a linear MRP curve `MRP(L) = g − h·L`:

```text
competitive:  g − hL = e + fL        →  L_c = (g − e) / (h + f),  w_c = e + f·L_c
monopsony:    g − hL = e + 2fL       →  L_m = (g − e) / (h + 2f), w_m = e + f·L_m
```

### The minimum-wage twist

A minimum wage `w̄` between `w_m` and `w_c` makes the labour cost flat at `w̄`
up to the supply curve. The monopsonist then hires `min((w̄ − e)/f,
(g − w̄)/h)`, which is **more** than `L_m`. You'll verify that claim.

### Analogy

The only big employer in a small town is like the only buyer at an auction.
It can pay less by buying less, and a floor on the price can actually
increase how much it buys.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement labour-demand and monopsony calculations.

1. `mrp(marginal_products, price)` → a list of MRPs.
2. `workers_hired(marginal_products, price, wage)` → hire in order while MRP ≥ wage. Stop at the first that fails.
3. `competitive_labor(g, h, e, f)` → `(L, w)` for MRP `g - hL` and supply `w = e + fL`.
4. `monopsony(g, h, e, f)` → `(L, w)`.
5. `with_min_wage(g, h, e, f, wmin)` → `(L, wmin)` hired by the monopsonist under a binding minimum wage:
   `L = min((wmin - e)/f, (g - wmin)/h)`.
""",
"starter": """
def mrp(marginal_products, price):
    raise NotImplementedError

def workers_hired(marginal_products, price, wage):
    raise NotImplementedError

def competitive_labor(g, h, e, f):
    raise NotImplementedError

def monopsony(g, h, e, f):
    raise NotImplementedError

def with_min_wage(g, h, e, f, wmin):
    raise NotImplementedError
""",
"answer": """
def mrp(marginal_products, price):
    return [mp * price for mp in marginal_products]

def workers_hired(marginal_products, price, wage):
    n = 0
    for v in mrp(marginal_products, price):
        if v < wage:
            break
        n += 1
    return n

def competitive_labor(g, h, e, f):
    L = (g - e) / (h + f)
    return L, e + f * L

def monopsony(g, h, e, f):
    L = (g - e) / (h + 2 * f)
    return L, e + f * L

def with_min_wage(g, h, e, f, wmin):
    return min((wmin - e) / f, (g - wmin) / h), wmin
""",
"tests": [
"""
assert mrp([10, 8, 6, 4], 15) == [150, 120, 90, 60]
assert workers_hired([10, 8, 6, 4], 15, 100) == 2 and workers_hired([10, 8, 6, 4], 15, 80) == 3
assert workers_hired([10, 8, 6, 4], 15, 200) == 0
""",
"""
Lc, wc = competitive_labor(100, 1, 20, 1)
Lm, wm = monopsony(100, 1, 20, 1)
assert (Lc, wc) == (40.0, 60.0)
assert abs(Lm - 80 / 3) < 1e-12 and abs(wm - (20 + 80 / 3)) < 1e-12
assert Lm < Lc and wm < wc                                # fewer jobs AND lower pay
""",
"""
Lm, wm = monopsony(100, 1, 20, 1)
L, w = with_min_wage(100, 1, 20, 1, 55)
assert wm < 55 < 60 and L == 35 and L > Lm                # a minimum wage raises employment here
L2, _ = with_min_wage(100, 1, 20, 1, 60)
assert L2 == 40.0                                         # set at the competitive wage: the competitive outcome
""",
],
"hint": "Monopsony uses the marginal cost of labour e + 2fL instead of the supply curve e + fL.",
},
})

QUIZ[0] = {
"title": "Module Quiz - Consumer, Producer, and Market Power",
"lesson": "# Module Quiz: Consumer, Producer, and Market Power\n\nChoice, welfare, taxes, strategy and labour markets.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "MU of apples is 20 and of bananas 12; apples cost $2 and bananas $1. To raise utility you should…",
  "choices": ["Buy more apples", "Buy more bananas: 12 per $ beats 10 per $", "Keep the same bundle", "Buy less of both"],
  "answer": 1, "why": "Compare MU per dollar: apples 20/2 = 10, bananas 12/1 = 12."},
 {"q": "Demand P = 120 − Q, supply P = 20 + Q. A $20 per-unit tax creates a deadweight loss of…",
  "choices": ["50", "100", "200", "400"],
  "answer": 1, "why": "Q* = 50; with the tax 120 − Q = 40 + Q → Q = 40; DWL = ½ × 20 × 10 = 100."},
 {"q": "Demand for a good is very inelastic and supply is elastic. Who bears most of a tax?",
  "choices": ["Sellers", "Buyers", "Split equally", "Whoever legally pays it"],
  "answer": 1, "why": "The less elastic side bears more of the burden, regardless of who writes the check."},
 {"q": "In a one-shot prisoner's dilemma, the Nash equilibrium is…",
  "choices": ["both cooperate", "both defect, though both would be better off cooperating", "one cooperates, one defects", "there is none"],
  "answer": 1, "why": "Defect is dominant for each, so (D, D) results even though (C, C) pays both more."},
 {"q": "Market shares are 50, 25, 25. What is the HHI?",
  "choices": ["100", "1,250", "3,750", "10,000"],
  "answer": 2, "why": "2,500 + 625 + 625 = 3,750: highly concentrated."},
 {"q": "Why can a minimum wage RAISE employment under monopsony?",
  "choices": ["It never can", "It removes the employer's incentive to hold down hiring to keep wages low", "It lowers productivity", "It cuts the labour supply"],
  "answer": 1, "why": "With a wage floor, hiring an extra worker no longer raises everyone else's pay, so the firm hires more."},
]},
}

# ======================================================= M1 Macro models
PRACTICE[1].append({
"title": "Practice - AD-AS and IS-LM Models",
"lesson": r"""
# Practice: AD-AS and IS-LM Models

> Hands-on companion to *Aggregate Demand and Aggregate Supply* and *Interest
> Rates and the IS-LM Intuition*.

### AD-AS

```text
AD:    Y = a − b·P
SRAS:  Y = c + d·P
LRAS:  Y = Y_potential
equilibrium:  P = (a − c)/(b + d),   Y = a − b·P
output gap = Y / Y_potential − 1
```

You'll write a classifier that, given the old and new equilibria, says which
kind of shock happened: demand or supply, positive or negative.

### IS-LM

```text
IS:  Y = A − m·r          (spending falls as the interest rate rises)
LM:  r = k + n·Y          (money demand pushes rates up as output rises)
solve:  Y = (A − m·k) / (1 + m·n),   r = k + n·Y
```

A fiscal expansion raises `A`. If the central bank lets the rate rise, output
rises **less** than the shift, because of **crowding out**. If it holds `r`
fixed, output rises by the full shift.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement small macro models.

1. `adas(a, b, c, d)` → `(P, Y)`.
2. `output_gap(Y, Y_pot)` → `Y / Y_pot - 1`.
3. `classify_shock(P0, Y0, P1, Y1)` → one of `"demand up"`, `"demand down"`, `"supply up"`, `"supply down"`
   (P and Y both up means demand up; P up and Y down means supply down; and so on).
4. `islm(A, m, k, n)` → `(Y, r)`.
5. `crowding_out(A, m, k, n, dA)` → `(dY_rate_rises, dY_rate_fixed)`. The first is the change in IS-LM output when
   A rises by dA. The second is `dA`, the full shift with the rate held fixed.
""",
"starter": """
def adas(a, b, c, d):
    raise NotImplementedError

def output_gap(Y, Y_pot):
    raise NotImplementedError

def classify_shock(P0, Y0, P1, Y1):
    raise NotImplementedError

def islm(A, m, k, n):
    raise NotImplementedError

def crowding_out(A, m, k, n, dA):
    raise NotImplementedError
""",
"answer": """
def adas(a, b, c, d):
    P = (a - c) / (b + d)
    return P, a - b * P

def output_gap(Y, Y_pot):
    return Y / Y_pot - 1

def classify_shock(P0, Y0, P1, Y1):
    up_p, up_y = P1 > P0, Y1 > Y0
    if up_p and up_y:
        return "demand up"
    if not up_p and not up_y:
        return "demand down"
    return "supply down" if up_p else "supply up"

def islm(A, m, k, n):
    Y = (A - m * k) / (1 + m * n)
    return Y, k + n * Y

def crowding_out(A, m, k, n, dA):
    y0, _ = islm(A, m, k, n)
    y1, _ = islm(A + dA, m, k, n)
    return y1 - y0, dA
""",
"tests": [
"""
assert adas(1200, 20, 400, 20) == (20.0, 800.0)
P, Y = adas(1200, 20, 300, 20)
assert (P, Y) == (22.5, 750.0) and abs(output_gap(Y, 800) + 0.0625) < 1e-12
assert classify_shock(20, 800, P, Y) == "supply down"
""",
"""
P1, Y1 = adas(1300, 20, 400, 20)
assert classify_shock(20, 800, P1, Y1) == "demand up"
P2, Y2 = adas(1100, 20, 400, 20)
assert classify_shock(20, 800, P2, Y2) == "demand down"
P3, Y3 = adas(1200, 20, 500, 20)
assert classify_shock(20, 800, P3, Y3) == "supply up"
""",
"""
Y, r = islm(1000, 50, -2, 0.005)
assert abs(Y - 880) < 1e-9 and abs(r - 2.4) < 1e-9
d_rise, d_fixed = crowding_out(1000, 50, -2, 0.005, 100)
assert abs(d_rise - 80) < 1e-9 and d_fixed == 100          # 20 of the 100 crowded out
""",
],
"hint": "Substitute the LM curve into IS: Y = A - m(k + nY) → Y(1 + mn) = A - mk.",
},
})

PRACTICE[1].append({
"title": "Practice - Simulating the Phillips Curve",
"lesson": r"""
# Practice: Simulating the Phillips Curve

> Hands-on companion to *The Phillips Curve and Inflation Expectations*.

```text
π_t = π^e_t − β·(u_t − u_n)
```

How people form `π^e` decides everything:

| Expectations | Rule | Holding u below u_n gives… |
|---|---|---|
| **adaptive** | π^e_t = π_{t−1} | inflation rising every year |
| **anchored** | π^e_t = target | a stable, slightly higher inflation |
| **partly anchored** | π^e_t = w·target + (1−w)·π_{t−1} | inflation rising, but levelling off |

You'll simulate all three and compute the **sacrifice ratio**: the extra
unemployment (in point-years) needed to bring inflation down by one point.

### Analogy

Adaptive expectations are a driver who sets their speed by the last mile
travelled: if you push the accelerator, the speed keeps climbing. Anchored
expectations are cruise control: pushes have only a temporary effect.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Simulate the expectations-augmented Phillips curve.

1. `inflation(expected, u, u_n, beta)` → `expected - beta*(u - u_n)`.
2. `simulate(unemployment, u_n, beta, pi0, mode, target=2.0, w=0.5)` → a list of inflation rates, one per entry of
   `unemployment`. `pi0` is last year's inflation. Expected inflation each year depends on `mode`:
   `"adaptive"` uses last year's actual inflation, `"anchored"` uses `target`, and `"partial"` uses
   `w*target + (1-w)*last`.
3. `sacrifice_ratio(unemployment, u_n, inflations, pi0)` → the sum of `(u - u_n)` over the years divided by the
   total fall in inflation (`pi0 - inflations[-1]`).
""",
"starter": """
def inflation(expected, u, u_n, beta):
    raise NotImplementedError

def simulate(unemployment, u_n, beta, pi0, mode, target=2.0, w=0.5):
    raise NotImplementedError

def sacrifice_ratio(unemployment, u_n, inflations, pi0):
    raise NotImplementedError
""",
"answer": """
def inflation(expected, u, u_n, beta):
    return expected - beta * (u - u_n)

def simulate(unemployment, u_n, beta, pi0, mode, target=2.0, w=0.5):
    out, last = [], pi0
    for u in unemployment:
        if mode == "adaptive":
            exp = last
        elif mode == "anchored":
            exp = target
        elif mode == "partial":
            exp = w * target + (1 - w) * last
        else:
            raise ValueError(mode)
        last = inflation(exp, u, u_n, beta)
        out.append(last)
    return out

def sacrifice_ratio(unemployment, u_n, inflations, pi0):
    return sum(u - u_n for u in unemployment) / (pi0 - inflations[-1])
""",
"tests": [
"""
assert inflation(2.0, 3.5, 4.5, 0.5) == 2.5
a = simulate([3.5] * 3, 4.5, 0.5, 2.0, "adaptive")
assert a == [2.5, 3.0, 3.5]
an = simulate([3.5] * 10, 4.5, 0.5, 2.0, "anchored")
assert all(x == 2.5 for x in an)                           # anchored: no acceleration
""",
"""
p = simulate([3.5] * 40, 4.5, 0.5, 2.0, "partial")
assert all(b >= a for a, b in zip(p, p[1:])) and abs(p[-1] - 3.0) < 1e-6   # levels off at 3%
assert simulate([4.5] * 5, 4.5, 0.5, 3.0, "adaptive") == [3.0] * 5         # at u_n inflation just persists
""",
"""
u = [6.5, 6.5]                                             # 2 points above u_n for 2 years
infl = simulate(u, 4.5, 0.5, 6.0, "adaptive")
assert infl == [5.0, 4.0]
assert sacrifice_ratio(u, 4.5, infl, 6.0) == 2.0           # 4 point-years buy 2 points of disinflation
""",
],
"hint": "Keep track of last year's actual inflation; expected inflation depends on the mode.",
},
})

PRACTICE[1].append({
"title": "Practice - The Solow Growth Model",
"lesson": r"""
# Practice: The Solow Growth Model

> Hands-on companion to *Economic Growth and Productivity*.

Per worker, with output `y = A·k^α`:

```text
k_next = s·A·k^α + (1 − δ)·k
steady state:  k* = (s·A / δ)^(1 / (1 − α))      y* = A·(k*)^α
```

What you'll discover by simulation:

1. **Convergence.** A poor economy (low k) grows faster than a rich one with the
   same parameters, because each machine adds more when machines are scarce.
2. **Saving raises levels, not growth.** Doubling `s` raises `y*`, but once
   there, growth is zero again.
3. **Only TFP (`A`) growth sustains growth.** Raise `A` by 2% a year and output
   per worker keeps growing, eventually at 2%/(1 − α) a year in this setup.

Also the **rule of 70** (years to double ≈ 70 / growth %) and **growth
accounting**:

```text
TFP growth = output growth − α·capital growth − (1 − α)·labour growth
```
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement the Solow model per worker.

1. `steady_state(s, delta, alpha, A=1.0)` → `(k*, y*)`.
2. `simulate(k0, s, delta, alpha, years, A=1.0, g_A=0.0)` → a list of y for years 0..years (length years+1).
   Each year compute `y = A*k**alpha`, then update `k = s*y + (1-delta)*k` and `A *= (1 + g_A)`.
3. `growth_rates(series)` → year-on-year growth rates.
4. `rule_of_70(pct)` → `70 / pct`. `doubling_years(pct)` → exact `ln 2 / ln(1 + pct/100)`.
5. `tfp_growth(gY, gK, gL, alpha)` → the residual.
""",
"starter": """
import math

def steady_state(s, delta, alpha, A=1.0):
    raise NotImplementedError

def simulate(k0, s, delta, alpha, years, A=1.0, g_A=0.0):
    raise NotImplementedError

def growth_rates(series):
    raise NotImplementedError

def rule_of_70(pct):
    raise NotImplementedError

def doubling_years(pct):
    raise NotImplementedError

def tfp_growth(gY, gK, gL, alpha):
    raise NotImplementedError
""",
"answer": """
import math

def steady_state(s, delta, alpha, A=1.0):
    k = (s * A / delta) ** (1 / (1 - alpha))
    return k, A * k ** alpha

def simulate(k0, s, delta, alpha, years, A=1.0, g_A=0.0):
    k, out = k0, []
    for _ in range(years + 1):
        y = A * k ** alpha
        out.append(y)
        k = s * y + (1 - delta) * k
        A *= 1 + g_A
    return out

def growth_rates(series):
    return [b / a - 1 for a, b in zip(series, series[1:])]

def rule_of_70(pct):
    return 70 / pct

def doubling_years(pct):
    return math.log(2) / math.log(1 + pct / 100)

def tfp_growth(gY, gK, gL, alpha):
    return gY - alpha * gK - (1 - alpha) * gL
""",
"tests": [
"""
k, y = steady_state(0.2, 0.05, 1 / 3)
assert abs(k - 8) < 1e-9 and abs(y - 2) < 1e-9
k2, y2 = steady_state(0.3, 0.05, 1 / 3)
assert abs(y2 / y - 1 - 0.2247) < 1e-3                      # +22% level
ys = simulate(8.0, 0.2, 0.05, 1 / 3, 50)
assert all(abs(v - 2) < 1e-9 for v in ys)                   # starting at k*: stays there
""",
"""
poor = growth_rates(simulate(1.0, 0.2, 0.05, 1 / 3, 30))
rich = growth_rates(simulate(6.0, 0.2, 0.05, 1 / 3, 30))
assert poor[0] > rich[0] > 0                               # convergence: poorer grows faster
far = simulate(1.0, 0.2, 0.05, 1 / 3, 400)
assert abs(far[-1] - 2) < 1e-3 and abs(growth_rates(far)[-1]) < 1e-5   # growth dies out
""",
"""
tech = growth_rates(simulate(8.0, 0.2, 0.05, 1 / 3, 400, g_A=0.02))
assert abs(tech[-1] - (1.02 ** 1.5 - 1)) < 1e-3              # sustained growth from TFP
assert rule_of_70(2) == 35 and abs(doubling_years(2) - 35.0028) < 1e-3
assert abs(tfp_growth(0.03, 0.04, 0.01, 0.3) - 0.011) < 1e-12
""",
],
"hint": "Steady state solves s·A·k^α = δ·k. In simulate, record y before updating k.",
},
})

QUIZ[1] = {
"title": "Module Quiz - Macroeconomic Models",
"lesson": "# Module Quiz: Macroeconomic Models\n\nAD-AS, IS-LM, the Phillips curve and growth.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "Prices fall and output rises. Which shock best fits?",
  "choices": ["A demand boom", "A positive supply shock, e.g. cheaper energy", "A recession from falling demand", "Stagflation"],
  "answer": 1, "why": "Supply shifting right lowers prices and raises output."},
 {"q": "In IS-LM, a fiscal expansion raises output by less than the IS shift because…",
  "choices": ["taxes rise automatically", "higher interest rates crowd out some private investment", "the money supply falls", "prices are fixed"],
  "answer": 1, "why": "As output rises, money demand pushes rates up, reducing investment."},
 {"q": "With adaptive expectations, holding unemployment below its natural rate leads to…",
  "choices": ["a permanently higher but stable inflation", "accelerating inflation", "deflation", "no change"],
  "answer": 1, "why": "Each year's inflation feeds next year's expectations, so inflation keeps rising."},
 {"q": "Why does a credible, anchored 2% target make disinflation cheaper?",
  "choices": ["It lowers taxes", "Expectations fall quickly, so less unemployment is needed", "It raises productivity", "It isn't cheaper"],
  "answer": 1, "why": "If people believe inflation will fall, wage and price setting adjusts without a long slump."},
 {"q": "In the Solow model, a permanent rise in the saving rate…",
  "choices": ["raises the long-run growth rate forever", "raises the level of income, with only temporary extra growth", "lowers income", "has no effect"],
  "answer": 1, "why": "Diminishing returns mean higher saving lifts the steady state, not long-run growth."},
 {"q": "Income per person grows 3.5% a year. Roughly how long until it doubles?",
  "choices": ["7 years", "20 years", "35 years", "50 years"],
  "answer": 1, "why": "Rule of 70: 70 / 3.5 = 20 years."},
]},
}

# ======================================================= M2 Money & finance
PRACTICE[2].append({
"title": "Practice - Money Creation and the Taylor Rule",
"lesson": r"""
# Practice: Money Creation and the Taylor Rule

> Hands-on companion to *How Banks Create Money* and *The Tools of Modern
> Monetary Policy*.

### Lending rounds

A first deposit `D`. Each bank keeps the reserve ratio `rr` and lends the
rest. Borrowers keep a fraction of each loan as cash, `cash_share`, and
deposit the rest. Simulate round by round:

```text
deposit_k → reserves = rr·deposit_k,  loan_k = deposit_k − reserves
next deposit = loan_k × (1 − cash_share)
```

With no cash leakage, total deposits approach `D / rr`.

### The money multiplier with cash

With `c` = cash / deposits, `m = (1 + c) / (rr + c)`. (Note that `c` here is a
**ratio** to deposits, not the share of each loan held as cash.)

### The Taylor rule

```text
i = r* + π + 0.5·(π − π*) + 0.5·gap
```

The **Taylor principle**: the policy rate should rise by **more** than one
point for each point of inflation, so that the **real** rate rises and cools
the economy. You'll check that the rule has a slope of 1.5 in π.

### Bond prices

A central bank buying bonds (QE) pushes their prices up and yields down. A
bond's price is the present value of its payments:

```text
price = Σ coupon / (1 + y)^t  +  face / (1 + y)^n
```
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement banking and policy arithmetic.

1. `lending_rounds(deposit, rr, rounds, cash_share=0.0)` → the list of deposits created in each round
   (the first item is `deposit`).
2. `total_deposits(deposit, rr, rounds, cash_share=0.0)` → the sum of the rounds.
3. `money_multiplier(rr, c=0.0)` → `(1 + c) / (rr + c)`.
4. `taylor(r_star, pi, pi_target, gap)` → the policy rate. `stance(actual, rule_rate)` → `"tight"` if actual > rule
   by more than 0.25, `"loose"` if it is lower by more than 0.25, else `"neutral"`.
5. `bond_price(face, coupon_rate, years, y)` → the price of an annual-coupon bond at yield `y`.
""",
"starter": """
def lending_rounds(deposit, rr, rounds, cash_share=0.0):
    raise NotImplementedError

def total_deposits(deposit, rr, rounds, cash_share=0.0):
    raise NotImplementedError

def money_multiplier(rr, c=0.0):
    raise NotImplementedError

def taylor(r_star, pi, pi_target, gap):
    raise NotImplementedError

def stance(actual, rule_rate):
    raise NotImplementedError

def bond_price(face, coupon_rate, years, y):
    raise NotImplementedError
""",
"answer": """
def lending_rounds(deposit, rr, rounds, cash_share=0.0):
    out, d = [], deposit
    for _ in range(rounds):
        out.append(d)
        d = d * (1 - rr) * (1 - cash_share)
    return out

def total_deposits(deposit, rr, rounds, cash_share=0.0):
    return sum(lending_rounds(deposit, rr, rounds, cash_share))

def money_multiplier(rr, c=0.0):
    return (1 + c) / (rr + c)

def taylor(r_star, pi, pi_target, gap):
    return r_star + pi + 0.5 * (pi - pi_target) + 0.5 * gap

def stance(actual, rule_rate):
    if actual > rule_rate + 0.25:
        return "tight"
    if actual < rule_rate - 0.25:
        return "loose"
    return "neutral"

def bond_price(face, coupon_rate, years, y):
    c = face * coupon_rate
    return sum(c / (1 + y) ** t for t in range(1, years + 1)) + face / (1 + y) ** years
""",
"tests": [
"""
r = lending_rounds(1000, 0.1, 3)
assert [round(x, 6) for x in r] == [1000, 900, 810]
assert abs(total_deposits(1000, 0.1, 500) - 10_000) < 1e-6
assert total_deposits(1000, 0.1, 500, cash_share=0.2) < 4000     # cash leakage shrinks it a lot
assert money_multiplier(0.1) == 10 and abs(money_multiplier(0.1, 0.2) - 4) < 1e-12
""",
"""
assert taylor(1, 4, 2, -1) == 5.5
assert abs((taylor(1, 5, 2, 0) - taylor(1, 4, 2, 0)) - 1.5) < 1e-12    # the Taylor principle
assert stance(4.5, 5.5) == "loose" and stance(6.0, 5.5) == "tight" and stance(5.6, 5.5) == "neutral"
""",
"""
assert abs(bond_price(1000, 0.05, 10, 0.05) - 1000) < 1e-9             # coupon = yield → par
assert bond_price(1000, 0.05, 10, 0.06) < 1000 < bond_price(1000, 0.05, 10, 0.04)
short = 1000 - bond_price(1000, 0.05, 2, 0.06)
long_ = 1000 - bond_price(1000, 0.05, 30, 0.06)
assert long_ > 4 * short                                              # long bonds swing far more
""",
],
"hint": "Each round's new deposit is the previous one times (1 - rr) times (1 - cash_share).",
},
})

PRACTICE[2].append({
"title": "Practice - Leverage, Margin Calls and a Bubble",
"lesson": r"""
# Practice: Leverage, Margin Calls and a Bubble

> Hands-on companion to *Financial Markets, Risk, and Bubbles*.

### Leverage

```text
leverage = position / own equity
equity return = leverage × asset return − (leverage − 1) × borrowing rate
```

(It is floored at −100%: you can't lose more than everything in a simple
account, though in reality you can end up owing money.)

### Margin calls

Buy at price `P0` with a loan of `L` per share. With maintenance margin `m`,
equity `(P − L)` must stay at least `m·P`:

```text
margin-call price = L / (1 − m)
```

### Risk-adjusted return

```text
Sharpe = (mean return − risk-free) / standard deviation
```

### A toy bubble

You'll simulate a market where a fraction of traders are **trend-followers**:

```text
P_next = P + κ·(V − P) + φ·(P − P_prev)
```

Value investors pull the price toward value `V` (strength κ). Trend-followers
push it in the direction it last moved (strength φ). With φ small the price
settles at V almost at once. When trend-chasing dominates (φ near 1, κ tiny), a
1% nudge grows into a long boom and bust that overshoots V by about 9%, and is
still swinging hundreds of periods later. You'll measure the peak overshoot.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement leverage and bubble helpers.

1. `levered_return(asset_return, leverage, borrow_rate=0.0)` → equity return, floored at -1.0.
2. `margin_call_price(loan_per_share, maintenance)` → `loan / (1 - maintenance)`.
3. `sharpe(returns, risk_free=0.0)` → use `statistics.mean` and `statistics.pstdev`.
4. `simulate_price(V, P0, P1, kappa, phi, steps)` → a list of prices `[P0, P1, ...]` with `steps` new prices added.
5. `max_overshoot(prices, V)` → `max(abs(p - V)) / V` over the prices after the first two.
""",
"starter": """
import statistics

def levered_return(asset_return, leverage, borrow_rate=0.0):
    raise NotImplementedError

def margin_call_price(loan_per_share, maintenance):
    raise NotImplementedError

def sharpe(returns, risk_free=0.0):
    raise NotImplementedError

def simulate_price(V, P0, P1, kappa, phi, steps):
    raise NotImplementedError

def max_overshoot(prices, V):
    raise NotImplementedError
""",
"answer": """
import statistics

def levered_return(asset_return, leverage, borrow_rate=0.0):
    r = leverage * asset_return - (leverage - 1) * borrow_rate
    return max(-1.0, r)

def margin_call_price(loan_per_share, maintenance):
    return loan_per_share / (1 - maintenance)

def sharpe(returns, risk_free=0.0):
    return (statistics.mean(returns) - risk_free) / statistics.pstdev(returns)

def simulate_price(V, P0, P1, kappa, phi, steps):
    ps = [P0, P1]
    for _ in range(steps):
        p, prev = ps[-1], ps[-2]
        ps.append(p + kappa * (V - p) + phi * (p - prev))
    return ps

def max_overshoot(prices, V):
    return max(abs(p - V) for p in prices[2:]) / V
""",
"tests": [
"""
assert abs(levered_return(0.10, 5) - 0.5) < 1e-12 and abs(levered_return(-0.10, 5) + 0.5) < 1e-12
assert levered_return(-0.30, 5) == -1.0
assert abs(levered_return(0.10, 2, 0.04) - 0.16) < 1e-12
assert abs(margin_call_price(50, 0.25) - 66.6667) < 1e-3
""",
"""
assert abs(sharpe([0.1, 0.0, 0.1, 0.0], 0.01) - (0.05 - 0.01) / 0.05) < 1e-12
""",
"""
calm = simulate_price(100, 100, 101, 0.2, 0.1, 200)
assert abs(calm[-1] - 100) < 1e-6 and max_overshoot(calm, 100) < 0.02
wild = simulate_price(100, 100, 101, 0.01, 0.99, 200)
assert max_overshoot(wild, 100) > 0.08                         # trend-chasing amplifies a 1% nudge
assert max_overshoot(wild, 100) > 3 * max_overshoot(calm, 100)
""",
],
"hint": "Each new price uses the last two: p + kappa*(V - p) + phi*(p - prev).",
},
})

QUIZ[2] = {
"title": "Module Quiz - Money, Banking, and Finance",
"lesson": "# Module Quiz: Money, Banking, and Finance\n\nMoney creation, policy tools, bonds, leverage and bubbles.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "Reserve ratio 20%, no cash leakage. A new $500 deposit can support at most how much in total deposits?",
  "choices": ["$600", "$1,000", "$2,500", "$5,000"],
  "answer": 2, "why": "500 / 0.20 = 2,500 in the textbook multiplier model."},
 {"q": "In the modern view of banking, what mainly limits lending?",
  "choices": ["A fixed reserve multiplier", "Loan demand, capital rules, risk and the central bank's rate", "The amount of cash printed", "Nothing"],
  "answer": 1, "why": "Loans create deposits; the constraints are profitability, risk, capital and the policy rate."},
 {"q": "Taylor rule: r* = 1, inflation 3%, target 2%, gap 0. What is the suggested policy rate?",
  "choices": ["3%", "4%", "4.5%", "6%"],
  "answer": 2, "why": "1 + 3 + 0.5 × 1 + 0 = 4.5%."},
 {"q": "When market yields rise, existing bond prices…",
  "choices": ["rise", "fall, and long-dated bonds fall more", "are unaffected", "fall only for short bonds"],
  "answer": 1, "why": "Prices and yields move inversely; longer bonds are more sensitive."},
 {"q": "You buy $100 of stock with $40 of your own money. The broker requires 25% equity. Below what price is there a margin call?",
  "choices": ["$75", "$80", "$60", "$40"],
  "answer": 1, "why": "Loan = $60; 60 / (1 − 0.25) = $80."},
 {"q": "Why can bubbles persist even when smart investors see them?",
  "choices": ["Regulation forbids selling", "Limits to arbitrage: betting against them is risky and costly while momentum continues", "Prices can't fall", "Bubbles always burst quickly"],
  "answer": 1, "why": "Short sellers can be wiped out before the bubble bursts — 'markets can stay irrational'."},
]},
}

# ======================================================= M3 Global & applied
PRACTICE[3].append({
"title": "Practice - Exchange Rates, PPP and Interest Parity",
"lesson": r"""
# Practice: Exchange Rates, PPP and Interest Parity

> Hands-on companion to *Exchange Rates and the Balance of Payments*.

Quote rates as **won per dollar** (KRW/USD), as Korean headlines do.

```text
PPP rate          = price in won / price in dollars   (for the same basket)
valuation of won  = PPP rate / market rate − 1          (negative → won undervalued)
cross rate        KRW/JPY = (KRW/USD) / (JPY/USD)
forward (CIP)     = spot × (1 + i_KRW) / (1 + i_USD)
real exchange rate = nominal × P_US / P_KR
```

### The balance of payments must balance

```text
current account + capital account + financial account + errors = 0
```

Here the financial account counts net **outflows** as positive: a country that
buys more foreign assets than foreigners buy of its own has a positive
financial account. A current-account surplus must be matched by such a net
outflow, and a deficit by a net inflow. You'll fill in the missing account.

### Analogy

A household that spends more than it earns (a current-account deficit) must
borrow or sell assets (a financial inflow). The books always balance.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement exchange-rate calculations. Rates are KRW per USD unless stated otherwise.

1. `ppp_rate(price_krw, price_usd)`.
2. `won_valuation(ppp, market)` → `ppp / market - 1`.
3. `cross_rate(krw_per_usd, jpy_per_usd)` → KRW per JPY.
4. `forward_rate(spot, i_krw, i_usd)`.
5. `real_rate(nominal, p_us, p_kr)` → `nominal * p_us / p_kr`.
6. `missing_account(current=None, capital=None, financial=None, errors=0.0)` → exactly one of the three accounts is
   None. Return its value so that `current + capital - financial + errors = 0`. (Financial is net outflows, so it
   enters with a minus sign.)
7. `convert(amount, from_ccy, to_ccy, rates)` → convert via USD. `rates` maps currency → units per USD, and
   `rates["USD"] = 1`.
""",
"starter": """
def ppp_rate(price_krw, price_usd):
    raise NotImplementedError

def won_valuation(ppp, market):
    raise NotImplementedError

def cross_rate(krw_per_usd, jpy_per_usd):
    raise NotImplementedError

def forward_rate(spot, i_krw, i_usd):
    raise NotImplementedError

def real_rate(nominal, p_us, p_kr):
    raise NotImplementedError

def missing_account(current=None, capital=None, financial=None, errors=0.0):
    raise NotImplementedError

def convert(amount, from_ccy, to_ccy, rates):
    raise NotImplementedError
""",
"answer": """
def ppp_rate(price_krw, price_usd):
    return price_krw / price_usd

def won_valuation(ppp, market):
    return ppp / market - 1

def cross_rate(krw_per_usd, jpy_per_usd):
    return krw_per_usd / jpy_per_usd

def forward_rate(spot, i_krw, i_usd):
    return spot * (1 + i_krw) / (1 + i_usd)

def real_rate(nominal, p_us, p_kr):
    return nominal * p_us / p_kr

def missing_account(current=None, capital=None, financial=None, errors=0.0):
    if [current, capital, financial].count(None) != 1:
        raise ValueError("exactly one account must be missing")
    if current is None:
        return financial - capital - errors
    if capital is None:
        return financial - current - errors
    return current + capital + errors

def convert(amount, from_ccy, to_ccy, rates):
    return amount / rates[from_ccy] * rates[to_ccy]
""",
"tests": [
"""
assert ppp_rate(5500, 5.5) == 1000
assert abs(won_valuation(1000, 1350) + 0.259259) < 1e-6
assert abs(cross_rate(1350, 150) - 9.0) < 1e-12
assert abs(forward_rate(1350, 0.03, 0.045) - 1330.622) < 1e-3
assert abs(real_rate(1350, 110, 100) - 1485) < 1e-9
""",
"""
assert missing_account(current=50, capital=0) == 50          # surplus → equal net outflow
assert missing_account(capital=0, financial=-30) == -30      # deficit financed by inflows
assert missing_account(current=50, financial=45, errors=-5) == 0
try:
    missing_account(current=1)
except ValueError:
    pass
else:
    raise AssertionError("two missing accounts must raise")
""",
"""
r = {"USD": 1, "KRW": 1350, "JPY": 150, "EUR": 0.9}
assert convert(100, "USD", "KRW", r) == 135_000
assert abs(convert(10_000, "JPY", "KRW", r) - 90_000) < 1e-9
assert abs(convert(convert(500, "EUR", "JPY", r), "JPY", "EUR", r) - 500) < 1e-9
""",
],
"hint": "Convert everything through USD: amount / rates[from] gives dollars; multiply by rates[to].",
},
})

PRACTICE[3].append({
"title": "Practice - Behavioral Biases in Code",
"lesson": r"""
# Practice: Behavioral Biases in Code

> Hands-on companion to *Behavioral Economics and Market Anomalies*.

### Prospect theory's value function

```text
v(x) = x^α               for gains  (x ≥ 0)
v(x) = −λ·(−x)^α         for losses
```

Typical estimates are α ≈ 0.88 and λ ≈ 2.25. A gamble is a list of
`(probability, outcome)`. People (roughly) accept it if `Σ p·v(x) ≥ 0`, even
when its expected value says otherwise.

### Present bias (β-δ discounting)

The value today of an amount `x` received after `t` days:

```text
t = 0:  x
t > 0:  β · δ^t · x
```

With β < 1 a person can prefer "\$100 now over \$110 tomorrow" but also
"\$110 in 31 days over \$100 in 30 days": a **preference reversal**. An
exponential discounter (β = 1) never reverses.

### The disposition effect

Investors tend to sell winners too early and hold losers too long. Given a
portfolio's purchase prices and current prices, you'll identify which
positions a loss-averse investor is tempted to sell (the gains).
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement behavioral-economics tools.

1. `value(x, alpha=0.88, lam=2.25)` → the prospect-theory value.
2. `expected_value(gamble)` and `prospect_value(gamble, alpha=0.88, lam=2.25)`, where a gamble is a list of
   `(p, x)`.
3. `accepts(gamble, **kw)` → `prospect_value >= 0`.
4. `pv(x, t, beta, delta)` → present value under β-δ discounting.
5. `chooses_later(x_soon, t_soon, x_late, t_late, beta, delta)` → True if `pv` of the later option is greater.
6. `reverses(x_soon, x_late, gap, far, beta, delta)` → True if the person picks soon at (0, gap) but late at
   (far, far+gap).
7. `tempted_to_sell(positions)` → the sorted names of positions with current price > purchase price.
   `positions` maps name → `(bought, now)`.
""",
"starter": """
def value(x, alpha=0.88, lam=2.25):
    raise NotImplementedError

def expected_value(gamble):
    raise NotImplementedError

def prospect_value(gamble, alpha=0.88, lam=2.25):
    raise NotImplementedError

def accepts(gamble, **kw):
    raise NotImplementedError

def pv(x, t, beta, delta):
    raise NotImplementedError

def chooses_later(x_soon, t_soon, x_late, t_late, beta, delta):
    raise NotImplementedError

def reverses(x_soon, x_late, gap, far, beta, delta):
    raise NotImplementedError

def tempted_to_sell(positions):
    raise NotImplementedError
""",
"answer": """
def value(x, alpha=0.88, lam=2.25):
    return x ** alpha if x >= 0 else -lam * (-x) ** alpha

def expected_value(gamble):
    return sum(p * x for p, x in gamble)

def prospect_value(gamble, alpha=0.88, lam=2.25):
    return sum(p * value(x, alpha, lam) for p, x in gamble)

def accepts(gamble, **kw):
    return prospect_value(gamble, **kw) >= 0

def pv(x, t, beta, delta):
    return x if t == 0 else beta * delta ** t * x

def chooses_later(x_soon, t_soon, x_late, t_late, beta, delta):
    return pv(x_late, t_late, beta, delta) > pv(x_soon, t_soon, beta, delta)

def reverses(x_soon, x_late, gap, far, beta, delta):
    near = chooses_later(x_soon, 0, x_late, gap, beta, delta)
    later = chooses_later(x_soon, far, x_late, far + gap, beta, delta)
    return (not near) and later

def tempted_to_sell(positions):
    return sorted(n for n, (b, now) in positions.items() if now > b)
""",
"tests": [
"""
coin = [(0.5, 150), (0.5, -100)]
assert expected_value(coin) == 25
assert accepts(coin) is False                                   # positive EV, still refused
assert accepts(coin, alpha=1.0, lam=2.0) is False and abs(prospect_value(coin, alpha=1.0, lam=2.0) + 25) < 1e-12
assert accepts([(0.5, 300), (0.5, -100)], alpha=1.0, lam=2.0) is True
assert value(0) == 0 and value(-10, 1.0, 2.0) == -20
""",
"""
assert chooses_later(100, 0, 110, 1, 0.7, 0.999) is False       # now beats tomorrow
assert chooses_later(100, 30, 110, 31, 0.7, 0.999) is True      # but waiting a day later is fine
assert reverses(100, 110, 1, 30, 0.7, 0.999) is True
assert reverses(100, 110, 1, 30, 1.0, 0.95) is False             # exponential: consistent
""",
"""
p = {"A": (100, 130), "B": (50, 40), "C": (20, 20), "D": (10, 12)}
assert tempted_to_sell(p) == ["A", "D"]
""",
],
"hint": "pv is x at t = 0 and beta * delta**t * x after that. A reversal means 'soon' wins when near, but 'late' wins when both are far.",
},
})

PRACTICE[3].append({
"title": "Practice - Building an Indicator Dashboard",
"lesson": r"""
# Practice: Building an Indicator Dashboard

> Hands-on companion to *Reading Advanced Economic Indicators*.

You'll turn raw data into the numbers analysts quote:

```text
PMI (diffusion index)   = % better + 0.5 × % same
year-over-year %        = x_t / x_{t−12} − 1          (monthly data)
3-month annualized %    = (x_t / x_{t−3})^4 − 1
revision                = latest estimate − first estimate
```

### Triangulation

Indicators disagree, so analysts combine them. You'll build a simple **signal
board**, where each indicator votes +1 (expansion), −1 (contraction) or 0:

| Indicator | +1 when | −1 when |
|---|---|---|
| PMI | > 50 | < 50 |
| Yield spread (10y − 2y) | > 0 | < 0 |
| Jobless claims (4-week avg change) | falling | rising |
| Real GDP growth | > 0 | < 0 |

The sum is a crude but honest summary of what the data agree on.

### Analogy

A single indicator is one witness. Several independent witnesses telling the
same story are much more convincing, and a mixed story is itself
information.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement indicator calculations. Percentages are in percent units (55 means 55).

1. `pmi(better_pct, same_pct, worse_pct)` → `better + 0.5*same`. Raise `ValueError` if the three don't sum to 100
   (tolerance 1e-6).
2. `yoy(series)` → percent change of the last value against the value 12 positions earlier.
3. `annualized_3m(series)` → `((last / series[-4]) ** 4 - 1) * 100`.
4. `revisions(estimates)` → `estimates[-1] - estimates[0]`.
5. `moving_avg_change(series, n=4)` → the average of the last n values minus the average of the n before those.
6. `signal_board(pmi_value, spread, claims, gdp_growth)` → dict `{name: vote}` with keys `pmi`, `curve`, `claims`
   and `gdp`, plus `"total"`. Claims votes +1 if `moving_avg_change(claims)` < 0 and −1 if > 0.
""",
"starter": """
def pmi(better_pct, same_pct, worse_pct):
    raise NotImplementedError

def yoy(series):
    raise NotImplementedError

def annualized_3m(series):
    raise NotImplementedError

def revisions(estimates):
    raise NotImplementedError

def moving_avg_change(series, n=4):
    raise NotImplementedError

def signal_board(pmi_value, spread, claims, gdp_growth):
    raise NotImplementedError
""",
"answer": """
def pmi(better_pct, same_pct, worse_pct):
    if abs(better_pct + same_pct + worse_pct - 100) > 1e-6:
        raise ValueError("shares must sum to 100")
    return better_pct + 0.5 * same_pct

def yoy(series):
    return (series[-1] / series[-13] - 1) * 100

def annualized_3m(series):
    return ((series[-1] / series[-4]) ** 4 - 1) * 100

def revisions(estimates):
    return estimates[-1] - estimates[0]

def moving_avg_change(series, n=4):
    return sum(series[-n:]) / n - sum(series[-2 * n:-n]) / n

def _vote(x):
    return 1 if x > 0 else (-1 if x < 0 else 0)

def signal_board(pmi_value, spread, claims, gdp_growth):
    board = {"pmi": _vote(pmi_value - 50), "curve": _vote(spread),
             "claims": -_vote(moving_avg_change(claims)), "gdp": _vote(gdp_growth)}
    board["total"] = sum(board.values())
    return board
""",
"tests": [
"""
assert pmi(30, 50, 20) == 55 and pmi(20, 50, 30) == 45
try:
    pmi(30, 50, 30)
except ValueError:
    pass
else:
    raise AssertionError("shares must sum to 100")
""",
"""
s = [100 + 0.25 * i for i in range(13)]
assert abs(yoy(s) - 3.0) < 1e-9
q = [100.0] * 9 + [102.0, 102.5, 102.8, 103.0]
assert abs(annualized_3m(q) - ((103 / 102) ** 4 - 1) * 100) < 1e-9 and abs(annualized_3m(q) - 3.98) < 0.01
assert revisions([150, 120, 90]) == -60
""",
"""
claims = [210, 212, 208, 210, 230, 240, 245, 250]
assert moving_avg_change(claims) == 31.25
b = signal_board(48.5, -0.4, claims, 0.3)
assert b == {"pmi": -1, "curve": -1, "claims": -1, "gdp": 1, "total": -2}
good = signal_board(54, 0.8, list(reversed(claims)), 0.6)
assert good["total"] == 4
""",
],
"hint": "yoy compares series[-1] with series[-13]; the 3-month annualized rate compares series[-1] with series[-4].",
},
})

QUIZ[3] = {
"title": "Module Quiz - The Global and Applied Economy",
"lesson": "# Module Quiz: The Global and Applied Economy\n\nExchange rates, the balance of payments, behavioral economics and indicators.\n",
"study": {"kind": "quiz", "questions": [
 {"q": "A basket costs ₩13,000 in Seoul and $10 in New York; the market rate is 1,400 ₩/$. By PPP the won is…",
  "choices": ["overvalued by about 7%", "undervalued by about 7%", "fairly valued", "undervalued by 30%"],
  "answer": 1, "why": "PPP rate = 1,300; 1,300 / 1,400 − 1 ≈ −7%: the won buys less abroad than at home."},
 {"q": "Korean rates are 3% and US rates 5%; spot is 1,350. The one-year forward rate is about…",
  "choices": ["1,376", "1,350", "1,324", "1,300"],
  "answer": 2, "why": "1,350 × 1.03 / 1.05 ≈ 1,324: the higher-yielding dollar trades at a forward discount."},
 {"q": "A country runs a large current-account deficit. Which must be true?",
  "choices": ["It is in recession", "It has an equal net financial inflow: foreigners lend to it or buy its assets", "Its currency must be pegged", "Its exports are zero"],
  "answer": 1, "why": "The BOP identity: a deficit on current account is financed by the financial account."},
 {"q": "Someone refuses a 50/50 bet to win $120 or lose $100. The best explanation is…",
  "choices": ["They can't do arithmetic", "Loss aversion: losses loom larger than gains", "Anchoring", "Herding"],
  "answer": 1, "why": "The EV is +$10, but with λ ≈ 2 the felt value is negative."},
 {"q": "A PMI survey: 25% better, 45% same, 30% worse. What is the reading?",
  "choices": ["47.5, contraction", "52.5, expansion", "45", "55"],
  "answer": 0, "why": "25 + 0.5 × 45 = 47.5 < 50."},
 {"q": "An index was 100 a year ago, 101 three months ago and 102 now. Which is true?",
  "choices": ["YoY 2%, but 3-month annualized ≈ 4%: momentum is picking up", "Both are 2%", "Growth is slowing", "The 3-month annualized rate is 1%"],
  "answer": 0, "why": "(102/101)^4 − 1 ≈ 4.0% vs 2% over the year: the recent pace is faster."},
]},
}
