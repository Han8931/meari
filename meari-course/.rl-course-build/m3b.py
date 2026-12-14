TOPICS = []

INV_HELPERS = '''
import math

def poisson_pmf(i, lam):
    if i < 0:
        return 0.0
    p = math.exp(-lam)
    for k in range(1, i + 1):
        p *= lam / k
    return p

def poisson_cdf(i, lam):
    return sum(poisson_pmf(k, lam) for k in range(i + 1)) if i >= 0 else 0.0

def inventory_transition_map(C, lam):
    out = {}
    for a in range(C + 1):
        for b in range(C + 1 - a):
            ip, b2 = a + b, C - a - b
            row = {(ip - i, b2): poisson_pmf(i, lam) for i in range(ip)}
            row[(0, b2)] = row.get((0, b2), 0.0) + 1 - poisson_cdf(ip - 1, lam)
            out[(a, b)] = row
    return out
'''

# ---------------------------------------------------------------- 3.7 stationary
TOPICS.append({
"title": "3.7 The Stationary Distribution",
"lesson": r"""
# The Stationary Distribution

> Book §3.7 (pp. 76–79).

## Definition

For a Markov process with no terminal states (`𝒮 = 𝒩`), a **stationary
distribution** `π : 𝒩 → [0, 1]` satisfies

```text
π(s') = Σ_s π(s) · 𝒫(s, s')        for every s'
```

In words: **if the state is distributed as π today, it is still distributed as π
tomorrow.** Under mild conditions (irreducible and aperiodic: every state
reachable, no forced cycles), the process forgets where it started and the
long-run fraction of time spent in each state converges to `π`.

### Analogy: a busy shopping mall

People constantly move between shops, but at 3 pm on a normal day the *number*
of people in each shop is roughly constant. Individuals move and the
proportions don't. That steady pattern of proportions is the stationary
distribution.

## Matrix form

With `π` as a column vector and `P` the `n × n` transition matrix:

```text
πᵀ = πᵀ · P      ⟺      Pᵀ · π = π
```

So `π` is an **eigenvector of `Pᵀ` with eigenvalue 1**, scaled to sum to 1. The
book uses `numpy.linalg.eig`. Without numpy there are two other classic routes,
and you will implement both:

### Route 1: power iteration (simulate the crowd)

Start from any distribution (e.g. uniform) and repeatedly apply `μ ← μ·P` until
it stops changing. This is the "crowd moving through rooms" picture from §3.5.
Simple and robust; it converges geometrically for well-behaved chains.

### Route 2: solve a linear system

`π(P − I) = 0` has a 1-dimensional solution space (one equation is redundant).
Replace one equation with the normalisation `Σ π = 1`, then solve the `n × n`
system with **Gaussian elimination** (row-reduce with partial pivoting). This is
exact up to round-off.

## The inventory example (C = 2, λ = 1)

```text
(0,0) 0.117   (0,1) 0.279   (0,2) 0.117   (1,0) 0.162   (1,1) 0.162   (2,0) 0.162
```

The most common evening state is **0 on hand, 1 on order** (28% of days). That's
useful for a store owner: the shelf is empty at closing more than half the time
(0.117 + 0.279 + 0.117 = 51%).

## Three representations of the same process

| Representation | Good for |
|---|---|
| **Functional** (`transition(s)` → distribution) | simulation; works for infinite state spaces |
| **Sparse** (transition map) | storage, display, graphs |
| **Dense** (matrix) | linear algebra: stationary distribution, value functions |
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Compute stationary distributions two ways, in pure Python.

1. `to_matrix(tmap)` → `(states, P)`: `states = list(tmap)` (insertion order) and `P` is the dense matrix as a list of lists.
2. `power_iteration(P, tol=1e-12, max_iter=100000)` → start uniform and repeat `mu = mu · P`
   until `max |Δ| < tol`. Return the list.
3. `solve_linear(A, b)` → solve `A x = b` with Gaussian elimination and partial pivoting.
   Do not modify the inputs. Raise `ValueError` if a pivot is (near) zero, i.e. `abs < 1e-12`.
4. `stationary_exact(P)` → build `A = (P − I)ᵀ`, replace the **last** row with all ones, set
   `b = [0, …, 0, 1]`, and solve.
5. `long_run_fraction(tmap, start, steps, seed)` → simulate the chain with `random.Random(seed)` for `steps` steps
   and return `{state: fraction of time steps spent there}`. Sample the next state by inverse CDF over the row's
   insertion order.

The inventory transition map builder is provided for testing.
""",
"starter": """
import random
from typing import Dict, List, Tuple
""" + INV_HELPERS + """
def to_matrix(tmap):
    raise NotImplementedError

def power_iteration(P, tol=1e-12, max_iter=100000):
    raise NotImplementedError

def solve_linear(A, b):
    raise NotImplementedError

def stationary_exact(P):
    raise NotImplementedError

def long_run_fraction(tmap, start, steps, seed):
    raise NotImplementedError
""",
"answer": """
import random
from typing import Dict, List, Tuple
""" + INV_HELPERS + """
def to_matrix(tmap):
    states = list(tmap)
    return states, [[tmap[s].get(t, 0.0) for t in states] for s in states]

def power_iteration(P, tol=1e-12, max_iter=100000):
    n = len(P)
    mu = [1.0 / n] * n
    for _ in range(max_iter):
        new = [sum(mu[i] * P[i][j] for i in range(n)) for j in range(n)]
        if max(abs(a - b) for a, b in zip(new, mu)) < tol:
            return new
        mu = new
    return mu

def solve_linear(A, b):
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-12:
            raise ValueError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        for r in range(n):
            if r != col:
                factor = M[r][col] / M[col][col]
                if factor:
                    for c in range(col, n + 1):
                        M[r][c] -= factor * M[col][c]
    return [M[i][n] / M[i][i] for i in range(n)]

def stationary_exact(P):
    n = len(P)
    A = [[P[j][i] - (1.0 if i == j else 0.0) for j in range(n)] for i in range(n)]
    A[-1] = [1.0] * n
    b = [0.0] * (n - 1) + [1.0]
    return solve_linear(A, b)

def long_run_fraction(tmap, start, steps, seed):
    rng = random.Random(seed)
    counts, s = {}, start
    for _ in range(steps):
        u, acc = rng.random(), 0.0
        for s2, p in tmap[s].items():
            acc += p
            if u < acc:
                break
        s = s2
        counts[s] = counts.get(s, 0) + 1
    return {k: v / steps for k, v in counts.items()}
""",
"tests": [
"""
x = solve_linear([[2.0, 1.0], [1.0, 3.0]], [3.0, 5.0])
assert abs(x[0] - 0.8) < 1e-12 and abs(x[1] - 1.4) < 1e-12
A = [[0.0, 1.0], [1.0, 0.0]]                     # needs pivoting
assert solve_linear(A, [2.0, 3.0]) == [3.0, 2.0] and A == [[0.0, 1.0], [1.0, 0.0]]
try:
    solve_linear([[1.0, 2.0], [2.0, 4.0]], [1.0, 2.0])
except ValueError:
    pass
else:
    raise AssertionError("singular system must raise")
""",
"""
states, P = to_matrix(inventory_transition_map(2, 1.0))
assert states == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (2, 0)]
book = [0.117, 0.279, 0.117, 0.162, 0.162, 0.162]
ex, pw = stationary_exact(P), power_iteration(P)
assert [round(v, 3) for v in ex] == book, ex
assert all(abs(a - b) < 1e-9 for a, b in zip(ex, pw))
# stationarity: pi P = pi
n = len(P)
assert all(abs(sum(ex[i] * P[i][j] for i in range(n)) - ex[j]) < 1e-12 for j in range(n))
""",
"""
tmap = inventory_transition_map(2, 1.0)
frac = long_run_fraction(tmap, (2, 0), 60000, seed=0)
states, P = to_matrix(tmap)
for s, v in zip(states, stationary_exact(P)):
    assert abs(frac.get(s, 0) - v) < 0.01, (s, frac.get(s), v)
""",
"""
# a bigger store: still a valid distribution, and the two methods agree
states, P = to_matrix(inventory_transition_map(6, 2.5))
ex, pw = stationary_exact(P), power_iteration(P)
assert abs(sum(ex) - 1) < 1e-12 and min(ex) > 0
assert all(abs(a - b) < 1e-8 for a, b in zip(ex, pw))
""",
],
"hint": "Gaussian elimination: for each column pick the row with the largest |entry| as pivot, swap it up, and eliminate that column from every other row.",
},
})

# ---------------------------------------------------------------- 3.8 MRP formalism
TOPICS.append({
"title": "3.8 Markov Reward Processes - P_R, P, R_T and R",
"lesson": r"""
# Markov Reward Processes: 𝒫_R, 𝒫, ℛ_T and ℛ

> Book §3.8 (pp. 79–82). Take your time here; this notation returns in every
> chapter.

## Adding rewards

A **Markov Reward Process (MRP)** is a Markov process where each transition
also emits a random **reward** `R_{t+1}`. The Markov property now covers the
pair:

```text
P[(R_{t+1}, S_{t+1}) | S_t, S_{t−1}, …] = P[(R_{t+1}, S_{t+1}) | S_t]
```

The sequence is `S_0, R_1, S_1, R_2, S_2, …`, and the reward **arrives with the
transition** (the book's convention, which is why rewards are indexed from 1).
The purpose of an MRP: compute how much (discounted) reward we expect to collect
from each state. There are still no decisions; those come in Chapter 4.

### Analogy: a taxi driver's day

Each ride takes the driver from one neighbourhood (state) to another and pays a
fare (reward). Fares are random and depend on where the ride starts and ends.
The question an MRP answers is *how much will I earn, on average, starting from
downtown?*

## Four functions, one process

From the most detailed to the most compact:

```text
𝒫_R(s, r, s')  = P[R_{t+1} = r, S_{t+1} = s' | S_t = s]       full joint law

𝒫(s, s')       = Σ_r 𝒫_R(s, r, s')                           the implicit Markov process

ℛ_T(s, s')     = E[R_{t+1} | S_t = s, S_{t+1} = s']
               = Σ_r 𝒫_R(s, r, s') · r / 𝒫(s, s')             expected reward of a transition

ℛ(s)           = E[R_{t+1} | S_t = s]
               = Σ_{s'} 𝒫(s, s') · ℛ_T(s, s') = Σ_{s',r} 𝒫_R(s, r, s') · r
```

* `𝒫_R` is the most general specification, and the code's input format.
* `𝒫` forgets the rewards.
* `ℛ_T` is how rewards are usually *specified* in practice ("moving from A to B
  pays on average x").
* `ℛ` is all you need to compute **values** (next lessons).

### Analogy continued

* `𝒫_R`: the full table "from downtown, P[fare = $12 and end at airport] = …"
* `𝒫`: "from downtown, where do rides end?" (ignore fares)
* `ℛ_T`: "downtown → airport pays $40 on average"
* `ℛ`: "a ride starting downtown pays $18 on average" (wherever it ends)

## In code

```python
class MarkovRewardProcess(MarkovProcess[S]):
    @abstractmethod
    def transition_reward(self, state) -> Distribution[Tuple[State[S], float]]: ...

    def transition(self, state):          # 𝒫 derived from 𝒫_R by dropping r
        d = self.transition_reward(state)
        return SampledDistribution(lambda: d.sample()[0])
```

Subclasses implement only `transition_reward` (that's `𝒫_R`), and `transition`
(that's `𝒫`) comes for free. `simulate_reward` yields `TransitionStep(state,
next_state, reward)` objects.

## A common trap

`ℛ(s)` is **not** the average of `ℛ_T(s, ·)` over next states. It is the
average **weighted by** `𝒫(s, s')`. Likewise `ℛ_T` must divide by `𝒫(s, s')`.
It's a conditional expectation.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Derive the implicit Markov process and the reward functions from 𝒫_R.

The input is `PR = {s: {(s_next, r): prob}}`. Keys are the non-terminal states.

1. `implicit_P(PR)` → `{s: {s_next: prob}}`, summing over rewards.
2. `reward_transition(PR)` → `{s: {s_next: E[R | s, s_next]}}`.
3. `reward_function(PR)` → `{s: E[R | s]}`.
4. `from_RT(P, RT)` → build `PR` back from `P` and `RT`, as `{s: {(s_next, RT[s][s_next]): P[s][s_next]}}`.
   This is the book's trick for specifying finite MRPs.
5. `simulate_rewards(PR, start, steps, rng)` → list of `(state, next_state, reward)` steps.
   Sample `(s_next, r)` by inverse CDF in insertion order, and stop early if `s_next` is not a key (terminal).
""",
"starter": """
import random
from typing import Dict, Hashable, List, Tuple

def implicit_P(PR):
    raise NotImplementedError

def reward_transition(PR):
    raise NotImplementedError

def reward_function(PR):
    raise NotImplementedError

def from_RT(P, RT):
    raise NotImplementedError

def simulate_rewards(PR, start, steps, rng):
    raise NotImplementedError
""",
"answer": """
import random
from typing import Dict, Hashable, List, Tuple

def implicit_P(PR):
    out = {}
    for s, row in PR.items():
        d = {}
        for (s2, _), p in row.items():
            d[s2] = d.get(s2, 0.0) + p
        out[s] = d
    return out

def reward_transition(PR):
    P = implicit_P(PR)
    out = {}
    for s, row in PR.items():
        num = {}
        for (s2, r), p in row.items():
            num[s2] = num.get(s2, 0.0) + p * r
        out[s] = {s2: num[s2] / P[s][s2] for s2 in num}
    return out

def reward_function(PR):
    return {s: sum(p * r for (_, r), p in row.items()) for s, row in PR.items()}

def from_RT(P, RT):
    return {s: {(s2, RT[s][s2]): p for s2, p in row.items()} for s, row in P.items()}

def simulate_rewards(PR, start, steps, rng):
    out, s = [], start
    for _ in range(steps):
        u, acc = rng.random(), 0.0
        for (s2, r), p in PR[s].items():
            acc += p
            if u < acc:
                break
        out.append((s, s2, r))
        if s2 not in PR:
            break
        s = s2
    return out
""",
"tests": [
"""
# Taxi: from Downtown, a ride to the Airport pays 40 or 50, to Uptown pays 10.
PR = {
  "Downtown": {("Airport", 40.0): 0.1, ("Airport", 50.0): 0.1, ("Uptown", 10.0): 0.8},
  "Uptown":   {("Downtown", 12.0): 1.0},
  "Airport":  {("Downtown", 45.0): 0.5, ("Home", 0.0): 0.5},
}
P = implicit_P(PR)
assert P["Downtown"] == {"Airport": 0.2, "Uptown": 0.8} and P["Airport"] == {"Downtown": 0.5, "Home": 0.5}
RT = reward_transition(PR)
assert abs(RT["Downtown"]["Airport"] - 45.0) < 1e-12 and RT["Downtown"]["Uptown"] == 10.0
R = reward_function(PR)
assert abs(R["Downtown"] - (0.1 * 40 + 0.1 * 50 + 0.8 * 10)) < 1e-12
assert abs(R["Airport"] - 22.5) < 1e-12
""",
"""
PR = {"a": {("a", 1.0): 0.25, ("a", 3.0): 0.25, ("b", -2.0): 0.5}, "b": {("a", 0.0): 1.0}}
P, RT, R = implicit_P(PR), reward_transition(PR), reward_function(PR)
# R(s) = sum_s' P(s,s') * RT(s,s') -- weighted, not a plain average
for s in PR:
    assert abs(R[s] - sum(P[s][s2] * RT[s][s2] for s2 in P[s])) < 1e-12
assert abs(R["a"] - 0.0) < 1e-12 and abs(RT["a"]["a"] - 2.0) < 1e-12
back = from_RT(P, RT)
assert back == {"a": {("a", 2.0): 0.5, ("b", -2.0): 0.5}, "b": {("a", 0.0): 1.0}}
assert reward_function(back) == R and implicit_P(back) == P     # same P and R, coarser rewards
""",
"""
import random
PR = {"x": {("x", 1.0): 0.5, ("end", 10.0): 0.5}}
tr = simulate_rewards(PR, "x", 1000, random.Random(0))
assert tr[-1][1] == "end" and all(step[1] == "x" for step in tr[:-1])
total = 0.0
for seed in range(4000):
    total += sum(r for _, _, r in simulate_rewards(PR, "x", 1000, random.Random(seed)))
assert abs(total / 4000 - 11.0) < 0.3      # E = E[#extra steps]*1 + 10 = 1 + 10
""",
],
"hint": "ℛ_T divides the reward-weighted probability mass by 𝒫(s, s'); ℛ(s) is just Σ p·r over the whole row.",
},
})

# ---------------------------------------------------------------- 3.9 inventory MRP simulated
TOPICS.append({
"title": "3.9 The Inventory MRP by Simulation",
"lesson": r"""
# The Inventory Store as a Markov Reward Process (by Simulation)

> Book §3.9 (pp. 82–84).

## Costs become negative rewards

Two costs hit the store:

* **Holding cost** `h` per bike left on hand overnight. That's the interest on the
  money tied up in stock, plus upkeep.
* **Stockout cost** `p` per unit of **missed demand**. That's lost profit plus an
  annoyed customer. Typically `p ≫ h`.

### The day, with money attached

```text
6pm   observe (α, β); order max(C − (α+β), 0)
      overnight holding cost: h · α
6am   receive β
8am   demand i arrives; missed demand = max(i − (α+β), 0) → stockout cost
6pm   reward R_{t+1} = −h·α − p·max(i − (α+β), 0);  observe S_{t+1}
```

For demand `i`:

```text
S_{t+1} = ( max(α+β−i, 0),  max(C−(α+β), 0) )
R_{t+1} = −h·α − p·max(i − (α+β), 0)
```

Different demands give different `(next state, reward)` pairs, so

```text
𝒫_R( (α,β), −hα − p·max(i−(α+β), 0), next(i) ) = e^{−λ} λ^i / i!     for i = 0, 1, 2, …
```

There are **infinitely many** outcomes, because every demand above the stock
level gives a different stockout cost. So this MRP can't be a finite table. The
book represents it **functionally**, as a `SampledDistribution` whose sampler
draws a Poisson demand and applies the two formulas. You built exactly that tool
in Chapter 2.

### Analogy: a lemonade stand

Lemons left overnight go soft (holding cost). Customers who arrive when you've
run out walk away angry (stockout cost). Order too much and lemons rot; order
too little and you lose sales. The order-up-to-C policy is one fixed answer to
the trade-off. Chapter 4 asks what the *best* order quantity is.

## Sampling a Poisson without numpy: Knuth's method

Multiply uniform random numbers until the product drops below `e^{−λ}`. The
number of multiplications minus one is Poisson(λ):

```python
L, k, prod = math.exp(-lam), 0, rng.random()
while prod > L:
    k += 1
    prod *= rng.random()
return k
```

It's fine for small λ; it uses about λ+1 uniforms per sample.

## What simulation tells you

The **long-run average reward** per day is the cost of running the store under
this policy. By the stationary distribution (§3.7) it equals `Σ_s π(s)·ℛ(s)`.
For `C=2, λ=1, h=1, p=10` that is about **−3.90 per day**. Your simulation should
land near it. Theory and simulation agreeing is the best evidence that your
model is coded right.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Simulate the inventory MRP.

1. `poisson_sample(lam, rng)` → Knuth's method.
2. `inventory_step(state, demand, capacity, holding_cost, stockout_cost)` → `(next_state, reward)` using the
   lesson's formulas. `state` is `(alpha, beta)`.
3. `SimpleInventoryMRP(capacity, lam, holding_cost, stockout_cost)` with `transition_reward(state, rng)` → one
   sampled `(next_state, reward)` (draw a demand, then call `inventory_step`).
4. `simulate(mrp, start, days, seed)` → list of `(state, next_state, reward)` over `days` days, using `random.Random(seed)`.
5. `average_daily_reward(mrp, start, days, seed)` → mean reward over the simulation.
6. `discounted_return_estimate(mrp, start, gamma, horizon, n, seed)` → average over `n` traces of
   `Σ_{t<horizon} gamma^t * R_{t+1}`, using one rng for all traces.
""",
"starter": """
import math, random
from typing import List, Tuple

def poisson_sample(lam: float, rng: random.Random) -> int:
    raise NotImplementedError

def inventory_step(state, demand, capacity, holding_cost, stockout_cost):
    raise NotImplementedError

class SimpleInventoryMRP:
    def __init__(self, capacity, lam, holding_cost, stockout_cost):
        raise NotImplementedError

def simulate(mrp, start, days, seed):
    raise NotImplementedError

def average_daily_reward(mrp, start, days, seed):
    raise NotImplementedError

def discounted_return_estimate(mrp, start, gamma, horizon, n, seed):
    raise NotImplementedError
""",
"answer": """
import math, random
from typing import List, Tuple

def poisson_sample(lam: float, rng: random.Random) -> int:
    L, k, prod = math.exp(-lam), 0, rng.random()
    while prod > L:
        k += 1
        prod *= rng.random()
    return k

def inventory_step(state, demand, capacity, holding_cost, stockout_cost):
    alpha, beta = state
    ip = alpha + beta
    next_state = (max(ip - demand, 0), max(capacity - ip, 0))
    reward = -holding_cost * alpha - stockout_cost * max(demand - ip, 0)
    return next_state, reward

class SimpleInventoryMRP:
    def __init__(self, capacity, lam, holding_cost, stockout_cost):
        self.capacity, self.lam = capacity, lam
        self.holding_cost, self.stockout_cost = holding_cost, stockout_cost

    def transition_reward(self, state, rng):
        d = poisson_sample(self.lam, rng)
        return inventory_step(state, d, self.capacity, self.holding_cost, self.stockout_cost)

def simulate(mrp, start, days, seed):
    rng, s, out = random.Random(seed), start, []
    for _ in range(days):
        s2, r = mrp.transition_reward(s, rng)
        out.append((s, s2, r))
        s = s2
    return out

def average_daily_reward(mrp, start, days, seed):
    tr = simulate(mrp, start, days, seed)
    return sum(r for _, _, r in tr) / len(tr)

def discounted_return_estimate(mrp, start, gamma, horizon, n, seed):
    rng, total = random.Random(seed), 0.0
    for _ in range(n):
        s, g, w = start, 0.0, 1.0
        for _ in range(horizon):
            s, r = mrp.transition_reward(s, rng)
            g += w * r
            w *= gamma
        total += g
    return total / n
""",
"tests": [
"""
import random, statistics
rng = random.Random(0)
xs = [poisson_sample(2.0, rng) for _ in range(30000)]
assert abs(statistics.mean(xs) - 2.0) < 0.03 and abs(statistics.pvariance(xs) - 2.0) < 0.08
assert min(xs) == 0
""",
"""
# (alpha, beta) = (1, 1), capacity 2, h = 1, p = 10
assert inventory_step((1, 1), 0, 2, 1.0, 10.0) == ((2, 0), -1.0)
assert inventory_step((1, 1), 2, 2, 1.0, 10.0) == ((0, 0), -1.0)
assert inventory_step((1, 1), 5, 2, 1.0, 10.0) == ((0, 0), -31.0)     # 3 missed customers
assert inventory_step((0, 0), 1, 2, 1.0, 10.0) == ((0, 2), -10.0)     # order 2, miss 1
""",
"""
mrp = SimpleInventoryMRP(2, 1.0, 1.0, 10.0)
tr = simulate(mrp, (0, 0), 1000, seed=1)
assert len(tr) == 1000 and all(a[1] == b[0] for a, b in zip(tr, tr[1:]))
assert all(s2[0] + s2[1] <= 2 for _, s2, _ in tr)
assert simulate(mrp, (0, 0), 50, seed=3) == simulate(mrp, (0, 0), 50, seed=3)
""",
"""
mrp = SimpleInventoryMRP(2, 1.0, 1.0, 10.0)
avg = average_daily_reward(mrp, (2, 0), 200000, seed=2)
assert abs(avg - (-3.8994)) < 0.06, avg          # = sum_s pi(s) R(s)
""",
"""
mrp = SimpleInventoryMRP(2, 1.0, 1.0, 10.0)
v = discounted_return_estimate(mrp, (0, 0), 0.9, 120, 3000, seed=4)
assert abs(v - (-43.596)) < 1.2, v               # the book's V((0,0)), next lessons compute it exactly
""",
],
"hint": "Knuth: L = exp(-lam); k = 0; prod = rng.random(); while prod > L: k += 1; prod *= rng.random(); return k.",
},
})

# ---------------------------------------------------------------- 3.10-3.11 finite MRP
TOPICS.append({
"title": "3.11 The Inventory as a Finite MRP",
"lesson": r"""
# The Inventory Store as a *Finite* MRP

> Book §3.10–3.11 (pp. 84–88).

## Finite MRPs

Some calculations, like the exact value function via linear algebra, need a
**finite** MRP: finitely many states **and** finitely many
`(next state, reward)` pairs from each state. Then `𝒫_R` is a finite table,
curried as

```text
𝒩 → ( 𝒮 × 𝒟 → [0, 1] )      i.e.   {state: {(next_state, reward): prob}}
```

The book's `FiniteMarkovRewardProcess` takes this mapping. It builds the implicit
`𝒫` (to reuse `FiniteMarkovProcess`), wraps terminal states, and precomputes the
**reward vector** `ℛ` (one entry per non-terminal state).

## The problem: infinitely many rewards

Selling out can happen with demand `ip, ip+1, ip+2, …`. Each gives a different
stockout cost, so there are infinitely many rewards.

## The trick: replace the reward with its conditional expectation

Instead of the pair `(S_{t+1}, R_{t+1})`, use `(S_{t+1}, ℛ_T(S_t, S_{t+1}))`.
That's the **expected** reward given where you started and where you ended up.
Since there are finitely many next states, there are finitely many pairs.

* Next on-hand > 0: no stockout, so `ℛ_T = −hα`.
* Next on-hand = 0: either demand was exactly `ip` (no stockout) or larger.
  Averaging the missed demand over those cases:

```text
ℛ_T((α,β), (0, C−ip)) = −hα − p · Σ_{j>ip} f(j)(j − ip) / Σ_{j≥ip} f(j)
                       = −hα − p · ( λ − ip·(1 − f(ip) / (1 − F(ip−1))) )
```

How the closed form arises: `Σ_{j≥ip} j f(j) = λ(1 − F(ip−2))` (a Poisson
identity), and some algebra gives the line above. In your exercise you will
compute it **both** ways, by brute-force sum and by formula, and check that
they agree. When deriving a formula, always check it against brute force.

## What you gain and what you lose

* ✅ `ℛ(s)`, `𝒫` and therefore values are **exactly** right: an expectation of
  an expectation is the same expectation.
* ❌ Sampled traces now show only the *mean* reward per transition, not the
  realistic variability (you can't see a disastrous −50 day any more).

This "replace by conditional expectation" move is very common in practice:
specify `𝒫` and `ℛ_T`, then assemble `𝒫_R` from them (the `from_RT` function
you wrote in §3.8).

## The reward vector (C=2, λ=1, h=1, p=10)

```text
(0,0) −10.000  (0,1) −3.679  (0,2) −1.036  (1,0) −4.679  (1,1) −2.036  (2,0) −3.036
```

`(0,0)` is the worst: an empty shelf and nothing coming, so every customer is
missed, an expected `λ = 1` of them at `p = 10`. `(0,2)` has the best immediate
reward: two bikes arriving and nothing held overnight.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Build the finite inventory MRP.

1. `stockout_reward_formula(alpha, beta, lam, h, p)` → `ℛ_T` for the sold-out transition, using the closed form.
2. `stockout_reward_bruteforce(alpha, beta, lam, h, p, terms=200)` → the same quantity from the defining ratio of sums,
   truncated at `terms`.
3. `inventory_finite_mrp(C, lam, h, p)` → `PR = {(a, b): {((a2, b2), reward): prob}}`.
   * For each next state with on-hand > 0 the reward is `-h*a`.
   * For the sold-out next state it is the formula value.
4. `reward_vector(PR)` → `{state: E[R | state]}`.

`poisson_pmf` and `poisson_cdf` are provided.
""",
"starter": """
import math

def poisson_pmf(i, lam):
    if i < 0:
        return 0.0
    q = math.exp(-lam)
    for k in range(1, i + 1):
        q *= lam / k
    return q

def poisson_cdf(i, lam):
    return sum(poisson_pmf(k, lam) for k in range(i + 1)) if i >= 0 else 0.0

def stockout_reward_formula(alpha, beta, lam, h, p):
    raise NotImplementedError

def stockout_reward_bruteforce(alpha, beta, lam, h, p, terms=200):
    raise NotImplementedError

def inventory_finite_mrp(C, lam, h, p):
    raise NotImplementedError

def reward_vector(PR):
    raise NotImplementedError
""",
"answer": """
import math

def poisson_pmf(i, lam):
    if i < 0:
        return 0.0
    q = math.exp(-lam)
    for k in range(1, i + 1):
        q *= lam / k
    return q

def poisson_cdf(i, lam):
    return sum(poisson_pmf(k, lam) for k in range(i + 1)) if i >= 0 else 0.0

def stockout_reward_formula(alpha, beta, lam, h, p):
    ip = alpha + beta
    prob = 1 - poisson_cdf(ip - 1, lam)
    return -h * alpha - p * (lam - ip * (1 - poisson_pmf(ip, lam) / prob))

def stockout_reward_bruteforce(alpha, beta, lam, h, p, terms=200):
    ip = alpha + beta
    num = sum(poisson_pmf(j, lam) * (j - ip) for j in range(ip + 1, ip + terms))
    den = sum(poisson_pmf(j, lam) for j in range(ip, ip + terms))
    return -h * alpha - p * num / den

def inventory_finite_mrp(C, lam, h, p):
    PR = {}
    for a in range(C + 1):
        for b in range(C + 1 - a):
            ip, b2 = a + b, C - a - b
            row = {((ip - i, b2), -h * a): poisson_pmf(i, lam) for i in range(ip)}
            row[((0, b2), stockout_reward_formula(a, b, lam, h, p))] = 1 - poisson_cdf(ip - 1, lam)
            PR[(a, b)] = row
    return PR

def reward_vector(PR):
    return {s: sum(q * r for (_, r), q in row.items()) for s, row in PR.items()}
""",
"tests": [
"""
for a, b in ((0, 0), (0, 1), (1, 1), (2, 0), (3, 2)):
    for lam in (0.5, 1.0, 3.0):
        f = stockout_reward_formula(a, b, lam, 1.0, 10.0)
        bf = stockout_reward_bruteforce(a, b, lam, 1.0, 10.0)
        assert abs(f - bf) < 1e-9, (a, b, lam, f, bf)
assert abs(stockout_reward_formula(0, 0, 1.0, 1.0, 10.0) - (-10.0)) < 1e-12   # miss all demand: -p*lam
""",
"""
PR = inventory_finite_mrp(2, 1.0, 1.0, 10.0)
R = {s: round(v, 3) for s, v in reward_vector(PR).items()}
assert R == {(0, 0): -10.0, (0, 1): -3.679, (0, 2): -1.036,
             (1, 0): -4.679, (1, 1): -2.036, (2, 0): -3.036}, R
""",
"""
PR = inventory_finite_mrp(4, 2.0, 0.5, 8.0)
for s, row in PR.items():
    assert abs(sum(row.values()) - 1) < 1e-12
    for (s2, r), q in row.items():
        if s2[0] > 0:
            assert r == -0.5 * s[0]
# The finite MRP has the same expected reward as the infinite one: check by brute force over demand
import math
def exact_R(a, b, lam, h, p):
    ip = a + b
    return sum(poisson_pmf(i, lam) * (-h * a - p * max(i - ip, 0)) for i in range(200))
R = reward_vector(PR)
for (a, b) in PR:
    assert abs(R[(a, b)] - exact_R(a, b, 2.0, 0.5, 8.0)) < 1e-9
""",
],
"hint": "The sold-out probability is 1 - F(ip-1); every other next state (ip - i, C - ip) with i < ip has reward -h*alpha.",
},
})

# ---------------------------------------------------------------- 3.12 value function
TOPICS.append({
"title": "3.12 The Value Function and the Bellman Equation",
"lesson": r"""
# The Value Function and the Bellman Equation

> Book §3.12 (pp. 88–90). The climax of the chapter.

## Return, again

```text
G_t = R_{t+1} + γ R_{t+2} + γ² R_{t+3} + … = Σ_{i>t} γ^{i−t−1} R_i
```

For terminating sequences, treat all rewards after termination as 0.

**Why discount?** (1) The sum may diverge without it. (2) It makes algorithms
tractable. (3) The **time value of money**: `γ = 1/(1+r)` for a per-period
rate `r`. (4) Our models are least reliable far in the future, so we trust
those rewards less. (5) People and animals measurably prefer sooner rewards.
`γ = 0` is myopic, and `γ = 1` is far-sighted (only safe for episodic problems).

## The Value Function

```text
V(s) = E[G_t | S_t = s]        for all non-terminal s
```

It's the long-run expected (discounted) reward from each state. For the store:
*how costly is it, all things considered, to close tonight in state (α, β)?*

## Bellman's recursion

Expand the expectation one step and use the Markov property:

```text
V(s) = ℛ(s) + γ · Σ_{s'∈𝒩} 𝒫(s, s') · V(s')                  (3.1)
```

**Value now = expected reward now + discounted expected value of where you land.**
Terminal states contribute nothing beyond the reward that led to them, which is
why the sum runs over `𝒩` only.

### Analogy: valuing a business

A shop is worth this year's expected profit plus the (discounted) worth of the
shop it will be next year. You don't need to forecast 50 years explicitly; you
only need "next year's value" for each possible situation. Every value is
defined through the others, a *self-consistent* system. That's the Bellman
equation, and it's the same recursion as the return, `G_t = R_{t+1} + γG_{t+1}`,
but with expectations.

## Matrix form and the direct solution

For a finite MRP with `m` non-terminal states, as vectors/matrices:

```text
V = ℛ + γ P V      ⟹      (I − γP) V = ℛ      ⟹      V = (I − γP)⁻¹ ℛ        (3.2)
```

That's one linear solve (in practice use a solver, never form the inverse).

**Book's numbers** (C=2, λ=1, h=1, p=10, γ=0.9):

```text
       ℛ(s)      V(s)
(0,0)  −10.000   −43.596
(0,1)   −3.679   −37.971   ← best value
(0,2)   −1.036   −37.329
(1,0)   −4.679   −38.971
(1,1)   −2.036   −38.329
(2,0)   −3.036   −39.329
```

`(0,2)` has the best *immediate* reward, yet `(0,1)` has the best *value*. The
long run disagrees with the short run, which is exactly why we compute values.

## When the direct solve stops working

Solving is `O(m³)`, which is hopeless for millions of states. The alternative is
to treat (3.1) as an **update rule** and iterate it:

```text
V_{k+1} = ℛ + γ P V_k
```

This converges to the same `V` for any start when `γ < 1`. The error shrinks by a
factor of `γ` each sweep (a *contraction*; Chapter 5). This iterative idea is
the seed of Dynamic Programming, and replacing the expectation with *samples*
is the seed of RL.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Compute MRP value functions three ways and check that they agree.

The input is the finite MRP format from the last lesson: `PR = {s: {(s_next, r): prob}}`.
Next states that are not keys are terminal.

1. `to_vectors(PR)` → `(states, P, R)`: `states` is the list of keys, `P` is the m×m matrix over non-terminal states
   (terminal mass dropped), and `R` is the reward vector.
2. `solve_linear(A, b)` → Gaussian elimination (you wrote it in §3.7. Write it again here).
3. `value_direct(PR, gamma)` → solve `(I − γP) V = R`. Return `{state: value}`.
4. `value_iterative(PR, gamma, tol=1e-10)` → iterate `V ← R + γ P V` from zeros until `max |ΔV| < tol`. Return a dict.
5. `bellman_residual(PR, gamma, V)` → `max_s |V(s) − (R(s) + γ Σ P(s,s') V(s'))|`.
   It should be ~0 for the true V.
""",
"starter": """
import math
from typing import Dict, List

def to_vectors(PR):
    raise NotImplementedError

def solve_linear(A, b):
    raise NotImplementedError

def value_direct(PR, gamma):
    raise NotImplementedError

def value_iterative(PR, gamma, tol=1e-10):
    raise NotImplementedError

def bellman_residual(PR, gamma, V):
    raise NotImplementedError
""",
"answer": """
import math
from typing import Dict, List

def to_vectors(PR):
    states = list(PR)
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    P = [[0.0] * m for _ in range(m)]
    R = [0.0] * m
    for s, row in PR.items():
        i = idx[s]
        for (s2, r), q in row.items():
            R[i] += q * r
            if s2 in idx:
                P[i][idx[s2]] += q
    return states, P, R

def solve_linear(A, b):
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-12:
            raise ValueError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        for r in range(n):
            if r != col and M[r][col]:
                f = M[r][col] / M[col][col]
                for c in range(col, n + 1):
                    M[r][c] -= f * M[col][c]
    return [M[i][n] / M[i][i] for i in range(n)]

def value_direct(PR, gamma):
    states, P, R = to_vectors(PR)
    m = len(states)
    A = [[(1.0 if i == j else 0.0) - gamma * P[i][j] for j in range(m)] for i in range(m)]
    return dict(zip(states, solve_linear(A, R)))

def value_iterative(PR, gamma, tol=1e-10):
    states, P, R = to_vectors(PR)
    m = len(states)
    V = [0.0] * m
    while True:
        V2 = [R[i] + gamma * sum(P[i][j] * V[j] for j in range(m)) for i in range(m)]
        if max(abs(a - b) for a, b in zip(V, V2)) < tol:
            return dict(zip(states, V2))
        V = V2

def bellman_residual(PR, gamma, V):
    states, P, R = to_vectors(PR)
    m = len(states)
    return max(abs(V[states[i]] - (R[i] + gamma * sum(P[i][j] * V[states[j]] for j in range(m))))
               for i in range(m))
""",
"tests": [
"""
# A one-state MRP: reward 1 forever -> V = 1/(1-gamma)
PR = {"s": {("s", 1.0): 1.0}}
assert abs(value_direct(PR, 0.9)["s"] - 10.0) < 1e-9
assert abs(value_iterative(PR, 0.9)["s"] - 10.0) < 1e-8
# terminal next states add nothing after their reward
PR2 = {"a": {("b", 2.0): 1.0}, "b": {("end", 5.0): 1.0}}
V = value_direct(PR2, 0.5)
assert abs(V["b"] - 5.0) < 1e-12 and abs(V["a"] - 4.5) < 1e-12
states, P, R = to_vectors(PR2)
assert states == ["a", "b"] and P == [[0.0, 1.0], [0.0, 0.0]] and R == [2.0, 5.0]
""",
"""
import math
def pmf(i, lam):
    q = math.exp(-lam)
    for k in range(1, i + 1):
        q *= lam / k
    return q
def cdf(i, lam):
    return sum(pmf(k, lam) for k in range(i + 1)) if i >= 0 else 0.0
def inventory(C, lam, h, p):
    PR = {}
    for a in range(C + 1):
        for b in range(C + 1 - a):
            ip, b2 = a + b, C - a - b
            row = {((ip - i, b2), -h * a): pmf(i, lam) for i in range(ip)}
            prob = 1 - cdf(ip - 1, lam)
            row[((0, b2), -h * a - p * (lam - ip * (1 - pmf(ip, lam) / prob)))] = prob
            PR[(a, b)] = row
    return PR
PR = inventory(2, 1.0, 1.0, 10.0)
V = {s: round(v, 3) for s, v in value_direct(PR, 0.9).items()}
assert V == {(0, 0): -43.596, (0, 1): -37.971, (0, 2): -37.329,
             (1, 0): -38.971, (1, 1): -38.329, (2, 0): -39.329}, V
Vi = value_iterative(PR, 0.9)
Vd = value_direct(PR, 0.9)
assert all(abs(Vi[s] - Vd[s]) < 1e-7 for s in PR)
assert bellman_residual(PR, 0.9, Vd) < 1e-9
assert bellman_residual(PR, 0.9, {s: 0.0 for s in PR}) > 1.0
""",
"""
# Higher gamma -> values further from the one-step rewards; gamma = 0 gives V = R
PR = {"x": {("y", 1.0): 1.0}, "y": {("x", -1.0): 0.5, ("y", 3.0): 0.5}}
V0 = value_direct(PR, 0.0)
_, _, R = to_vectors(PR)
assert abs(V0["x"] - R[0]) < 1e-12 and abs(V0["y"] - R[1]) < 1e-12
""",
],
"hint": "Build A = I − γP, then solve A V = R. For the iterative version, each sweep is V2[i] = R[i] + γ Σ_j P[i][j] V[j].",
},
})

# ---------------------------------------------------------------- 3.12 practice MC
TOPICS.append({
"title": "3.12 Practice - Learning the Value Function from Experience",
"lesson": r"""
# Practice: Learning the Value Function from Experience

> Connects §3.12 to Chapter 11. This is your first real RL algorithm on the
> book's own example.

## Same question, no model

The previous lesson computed the store's value function **from the model**:
the Poisson demand, `𝒫` and `ℛ`. Imagine you are a new manager who doesn't know
the demand distribution. All you have is the store's **history**: a long log of
`(state, reward)` day after day.

Can you still estimate `V(s)`? Yes. For every day in the log, compute the
discounted sum of the rewards that followed, and average those by state. That's
**Monte-Carlo prediction**. No `λ`, no `𝒫`, no formulas, just data.

### Analogy: valuing a house without an appraisal model

An appraiser with a model of the market can compute a value. Without one, you
look at what similar houses *actually sold for* and average. Monte-Carlo is
"look at what actually happened next, many times, and average".

## From one long trace

A continuing process has no episodes. Use a long simulated trace
`S_0, R_1, S_1, R_2, …` and, for each time `t`, the **truncated** return

```text
G_t ≈ Σ_{k=0}^{H−1} γ^k R_{t+k+1}
```

With `γ = 0.9` and `H = 150`, the neglected tail is at most `γ^H · max|R|/(1−γ)`,
which is negligible. Compute all `G_t` in one **backward pass** with a fixed
window, or simply loop. Then the value estimate for state `s` is the average of
`G_t` over the times `t` when `S_t = s`.

## Temporal-Difference: learn from one step at a time

Monte-Carlo must wait `H` steps to know a return. **TD(0)** instead updates after
every single step, using its *own current estimate* of the next state's value as
a stand-in for the rest of the return:

```text
V(S_t) ← V(S_t) + α · ( R_{t+1} + γ·V(S_{t+1}) − V(S_t) )
                        └────── TD target ──────┘
```

Compare with the Bellman equation `V(s) = E[R + γV(s')]`: TD is a **sampled
Bellman equation**. Each step nudges `V(s)` toward one sample of its right-hand
side. Using an estimate to improve an estimate is called **bootstrapping**. It
is Chapter 11's central idea, and you're implementing it now on a problem where
you know the exact answer.

| Method | Needs model? | Uses | Waits |
|---|---|---|---|
| Linear solve / DP | yes | `𝒫`, `ℛ` | no |
| Monte-Carlo | no | full returns | until the return is known |
| TD(0) | no | one step + own estimate | no (online) |
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Estimate the inventory value function from simulated experience only.

A simulator `simulate_trace(steps, seed)` is provided (C=2, λ=1, h=1, p=10, start (0,0)).
It returns a list of `(state, reward, next_state)` triples. You may NOT use the demand distribution.

1. `truncated_returns(rewards, gamma, horizon)` → list where element `t` is `Σ_{k<horizon, t+k<len} gamma^k rewards[t+k]`.
   Only produce entries for `t` with a full window (`t + horizon <= len(rewards)`).
   Make it `O(len)` with a sliding window: `G_t = r_t + γ·G_{t+1} − γ^H·r_{t+H}`.
2. `mc_estimate(trace, gamma, horizon)` → `{state: average G_t over the t where trace[t][0] == state}`.
3. `td0_estimate(trace, gamma, alpha)` → start from zeros (dict default 0.0). For each step apply
   `V[s] += alpha * (r + gamma * V[s2] - V[s])`. Return the dict.
""",
"starter": """
import math, random

def _pois(lam, rng):
    L, k, prod = math.exp(-lam), 0, rng.random()
    while prod > L:
        k += 1
        prod *= rng.random()
    return k

def simulate_trace(steps, seed, C=2, lam=1.0, h=1.0, p=10.0):
    rng, s, out = random.Random(seed), (0, 0), []
    for _ in range(steps):
        d = _pois(lam, rng)
        ip = s[0] + s[1]
        s2 = (max(ip - d, 0), max(C - ip, 0))
        r = -h * s[0] - p * max(d - ip, 0)
        out.append((s, r, s2))
        s = s2
    return out

def truncated_returns(rewards, gamma, horizon):
    raise NotImplementedError

def mc_estimate(trace, gamma, horizon):
    raise NotImplementedError

def td0_estimate(trace, gamma, alpha):
    raise NotImplementedError
""",
"answer": """
import math, random

def _pois(lam, rng):
    L, k, prod = math.exp(-lam), 0, rng.random()
    while prod > L:
        k += 1
        prod *= rng.random()
    return k

def simulate_trace(steps, seed, C=2, lam=1.0, h=1.0, p=10.0):
    rng, s, out = random.Random(seed), (0, 0), []
    for _ in range(steps):
        d = _pois(lam, rng)
        ip = s[0] + s[1]
        s2 = (max(ip - d, 0), max(C - ip, 0))
        r = -h * s[0] - p * max(d - ip, 0)
        out.append((s, r, s2))
        s = s2
    return out

def truncated_returns(rewards, gamma, horizon):
    n = len(rewards)
    if n < horizon:
        return []
    gh = gamma ** horizon
    g = sum(gamma ** k * rewards[n - horizon + k] for k in range(horizon))
    out = [0.0] * (n - horizon + 1)
    out[-1] = g
    for t in range(n - horizon - 1, -1, -1):
        g = rewards[t] + gamma * g - gh * rewards[t + horizon]
        out[t] = g
    return out

def mc_estimate(trace, gamma, horizon):
    G = truncated_returns([r for _, r, _ in trace], gamma, horizon)
    sums, counts = {}, {}
    for t, g in enumerate(G):
        s = trace[t][0]
        sums[s] = sums.get(s, 0.0) + g
        counts[s] = counts.get(s, 0) + 1
    return {s: sums[s] / counts[s] for s in sums}

def td0_estimate(trace, gamma, alpha):
    V = {}
    for s, r, s2 in trace:
        v = V.get(s, 0.0)
        V[s] = v + alpha * (r + gamma * V.get(s2, 0.0) - v)
    return V
""",
"tests": [
"""
rs = [1.0, 2.0, 3.0, 4.0, 5.0]
G = truncated_returns(rs, 0.5, 2)
assert len(G) == 4 and all(abs(a - b) < 1e-12 for a, b in zip(G, [2.0, 3.5, 5.0, 6.5])), G
assert truncated_returns([1.0], 0.9, 3) == []
import random
rng = random.Random(1)
rs = [rng.uniform(-5, 5) for _ in range(500)]
G = truncated_returns(rs, 0.9, 40)
for t in (0, 17, 300, len(G) - 1):
    assert abs(G[t] - sum(0.9 ** k * rs[t + k] for k in range(40))) < 1e-9
""",
"""
import time
t0 = time.time(); truncated_returns([1.0] * 300000, 0.9, 200); assert time.time() - t0 < 1.5, "must be O(n)"
""",
"""
truth = {(0, 0): -43.596, (0, 1): -37.971, (0, 2): -37.329,
         (1, 0): -38.971, (1, 1): -38.329, (2, 0): -39.329}
mc = mc_estimate(simulate_trace(200000, seed=5), 0.9, 150)
for s, v in truth.items():
    assert abs(mc[s] - v) < 0.8, (s, mc[s], v)
""",
"""
truth = {(0, 0): -43.596, (0, 1): -37.971, (0, 2): -37.329,
         (1, 0): -38.971, (1, 1): -38.329, (2, 0): -39.329}
td = td0_estimate(simulate_trace(300000, seed=6), 0.9, 0.005)
for s, v in truth.items():
    assert abs(td[s] - v) < 1.5, (s, td[s], v)
# the ranking that matters to the manager is recovered: (0,1) is the best state, (0,0) the worst
assert max(td, key=td.get) in ((0, 1), (0, 2)) and min(td, key=td.get) == (0, 0)
""",
],
"hint": "Sliding window: start from the last full window's sum, then move left with G_t = r_t + γ·G_{t+1} − γ^H·r_{t+H}.",
},
})

# ---------------------------------------------------------------- review
TOPICS.append({
"title": "Chapter 3 Review - Markov Property and Bellman Equation",
"lesson": r"""
# Chapter 3 Review: the Markov Property and the Bellman Equation

> Book §3.13 (p. 91).

The chapter's two big ideas:

1. **The Markov property**: design the state so the future depends only on the
   present. This is what lets us reason and compute efficiently about sequential
   uncertainty. *It's a modelling choice*: augment the state (previous move,
   counters, on-order stock, time) until it holds.
2. **The Bellman equation**: the value function is defined recursively,
   `V(s) = ℛ(s) + γ Σ 𝒫(s,s') V(s')`. It, and its optimality version in Chapter 4,
   is the core of *all* Dynamic Programming and RL algorithms.

## The ladder so far

```text
Markov Process        states + transitions 𝒫                   (§3.1–3.7)
  + rewards       →   Markov Reward Process 𝒫_R, ℛ, V           (§3.8–3.12)
  + actions       →   Markov Decision Process (Chapter 4)
```

## One-page cheat sheet

| Object | Meaning |
|---|---|
| `𝒩, 𝒯` | non-terminal / terminal states |
| `μ` | start-state distribution (separate from the rules `𝒫`) |
| `𝒫(s,s')` | transition probabilities |
| `π` (stationary) | `πᵀ = πᵀP`; long-run fraction of time in each state |
| `𝒫_R(s,r,s')` | joint law of reward and next state |
| `ℛ_T(s,s')` | expected reward of a transition |
| `ℛ(s)` | expected next reward from `s` |
| `G_t` | discounted return `R_{t+1} + γG_{t+1}` |
| `V(s)` | `E[G_t | S_t = s]` |
| Bellman | `V = ℛ + γPV`, so `V = (I − γP)⁻¹ℛ` |

## What you built

Process simulators with generators, a `Categorical`, the State hierarchy and
`MarkovProcess.simulate`, finite transition maps with validation, the inventory
model from scratch, stationary distributions (power iteration and Gaussian
elimination), MRP reward functions, and value functions three ways: linear
solve, iteration, and learning from experience (Monte-Carlo and TD). That last
one is already RL.

**Next (Part 2): Chapter 4, Markov Decision Processes.** The store manager will
finally *choose* the order quantity, and we will ask for the *best* policy.
""",
"study": {
"kind": "quiz",
"questions": [
 {"q": "A process's next price depends on the current price AND the direction of the last move. Which state makes it Markov with the least information while still giving the price?",
  "choices": ["The current price X_t", "The last move X_t − X_{t−1} alone", "The pair (X_t, X_t − X_{t−1})", "The full history X_0..X_t"],
  "answer": 2,
  "why": "The pair is Markov and lets us read the price; the last move alone loses the price, and the full history is Markov but not minimal."},
 {"q": "In the inventory example, why must the state include the on-order quantity β?",
  "choices": ["Because holding cost depends on β", "Because orders take 36 hours to arrive, so tomorrow's stock depends on what's in transit", "To make the state space infinite", "Because demand depends on β"],
  "answer": 1,
  "why": "With a lead time, what is on the truck determines tomorrow's available stock; without it the transitions are not Markov."},
 {"q": "What does the stationary distribution π describe?",
  "choices": ["The distribution of the start state", "The long-run fraction of time spent in each state", "The value of each state", "The probability of terminating"],
  "answer": 1,
  "why": "π satisfies π = πP: if the state is distributed as π it stays so, and it is the long-run occupancy of states."},
 {"q": "How is ℛ(s) obtained from ℛ_T(s, s')?",
  "choices": ["Plain average of ℛ_T(s, ·) over next states", "Σ_{s'} 𝒫(s, s')·ℛ_T(s, s')", "max over s' of ℛ_T(s, s')", "ℛ_T(s, s) only"],
  "answer": 1,
  "why": "ℛ(s) = E[R_{t+1} | S_t = s] weights each transition's expected reward by its probability."},
 {"q": "Which expression is the Bellman equation for an MRP?",
  "choices": ["V(s) = ℛ(s) + γ Σ_{s'} 𝒫(s,s') V(s')", "V(s) = max_{s'} ℛ_T(s,s')", "V(s) = Σ_{s'} 𝒫(s,s') ℛ(s')", "V(s) = ℛ(s) / (1 − γ)"],
  "answer": 0,
  "why": "Value now = expected immediate reward + discounted expected value of the next state."},
 {"q": "In the book's inventory numbers, (0,2) has the best immediate reward but (0,1) has the best value. What does this illustrate?",
  "choices": ["A bug in the book", "That γ must be 0", "That long-run value can disagree with immediate reward, which is why we compute values", "That the stationary distribution is uniform"],
  "answer": 2,
  "why": "Being in a state also determines where you go next; the value function accounts for all future consequences."},
 {"q": "TD(0) updates V(S_t) toward R_{t+1} + γ V(S_{t+1}). What is this idea called?",
  "choices": ["Exploration", "Bootstrapping: improving an estimate using another estimate", "Stationarity", "Currying"],
  "answer": 1,
  "why": "TD uses its own current estimate of the next state's value as part of the target — a sampled Bellman equation."},
 {"q": "When does solving V = (I − γP)⁻¹ℛ directly become impractical?",
  "choices": ["When γ < 1", "When there are terminal states", "When the state space is very large (the solve is roughly cubic in the number of states)", "When rewards are negative"],
  "answer": 2,
  "why": "Large state spaces force iterative (DP) and sampling-based (RL) methods instead of a direct linear solve."},
],
},
})
