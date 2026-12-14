TOPICS = []

# ---------------------------------------------------------------- 1.4
TOPICS.append({
"title": "1.4 What RL Solves - Stochastic Control",
"lesson": r"""
# What RL Solves: Stochastic Control

> Book: *Foundations of RL with Applications in Finance*, §1.1–1.4 (pp. 17–21).

Reinforcement Learning is often introduced as "learning from rewards". That is
true but it hides the more useful question: **what kind of problem is RL for?**
The book's answer is a phrase worth memorising:

> **Sequential Optimal Decisioning under Uncertainty.**

## RL in plain words

Imagine teaching a dog a new trick. You cannot explain the trick in words.
You can only react: a treat when it does something good, nothing (or "no!")
when it doesn't. Over many tries the dog works out *which behaviour, in which
situation, leads to treats*. That is reinforcement learning:

| Dog training | RL term |
|---|---|
| the dog | **agent** (the learner/decision-maker) |
| the room, you, the ball | **environment** (everything the agent doesn't control) |
| what the dog sees/feels right now | **state** |
| sit, roll, fetch | **action** |
| treat / no treat | **reward** (a single number) |
| the habit it ends up with | **policy** (state → action) |

Three things make it harder than it sounds — and they are exactly what the
rest of the book is about:

1. **Delayed treats.** In chess a great move pays off twenty moves later. Which
   move deserved the credit?
2. **No teacher.** Nobody says "the right action was X". A small reward does not
   tell you what would have been better.
3. **Try new things or repeat what worked?** A restaurant analogy: keep going to
   your favourite place (*exploit*) or try the new one that might be better
   (*explore*)?

A finance translation: the **agent** is your trading algorithm, the
**environment** is the market, the **state** is prices + your holdings + time,
the **action** is a trade, and the **reward** is profit (or utility of wealth).

Now take the book's slogan one word at a time — each word is a distinct
technical idea.

## Uncertainty → stochastic processes

The world serves up *random variables that evolve over time*: tomorrow's stock
price, next week's customer demand, the weather. A sequence of random variables
indexed by time is a **stochastic process**. Modelling these evolutions well is
hard, and much of the book (starting with Chapter 3) is about representing them
so that computation stays tractable.

## Optimal decisions → optimization

There is a single, well-defined number we want to make as large as possible:
investment value, profit, safety, time-to-destination, or a blend of several
objectives folded into one score. "Optimal" means *maximize that objective*.

## Sequential → dynamic decisions

We do not decide once. As time moves forward the random variables take new
values and the best decision *changes with the circumstances*. A portfolio
allocation that was right on Monday may be wrong after Tuesday's crash.
Because the optimal decision is not static, the literature also calls these
**dynamic decisions**.

## Put together: control

Combine the three and you get problems where you must **keep steering against
the uncertainty towards the goal**. Persistent steering is *control*, so the
umbrella term is **Stochastic Control**. RL is a *class of algorithms* for
solving stochastic control problems — not the problem itself.

| Word in the slogan | Technical term | Finance example |
|---|---|---|
| Uncertainty | stochastic process | random daily returns |
| Optimal | optimization of an objective | maximise expected utility of wealth |
| Sequential | dynamic decisions | rebalance every day |
| (all three) | stochastic control | dynamic asset allocation |

## Why so much jargon?

The same ideas grew up independently in **Control Theory** (engineering),
**Operations Research** and **Artificial Intelligence** (computer science) —
plus economics, neuroscience and psychology. Each field brought its own words:
"cost" vs "reward", "controller" vs "agent", "plant" vs "environment". Knowing
they are the same thing removes much of RL's mystique.

## RL vs the rest of Machine Learning

Machine Learning infers models from data. Supervised and unsupervised learning
mostly **minimise** a fitting error: make a model match the data. RL is more
ambitious: it learns *which behaviour to exercise* so as to **maximise** an
objective. The data it learns from is itself produced by its own decisions —
a crucial difference we will meet again (exploration, Chapter 15).

## How the book teaches (and how to use this course)

The book balances **rigour** (undergraduate probability, optimisation,
statistics, linear algebra) with **intuition** (mental models, visual examples)
and **code** (bare-bones Python written to mirror the maths). Two ideas recur
everywhere and are worth watching for from the start:

1. the **Bellman (Optimality) Equation**, and
2. **Generalized Policy Iteration**.

Plan on writing equations out by hand and implementing each new idea in a few
lines of Python. Every code exercise in this course is designed so that the
code *is* the mathematics, just executable.
""",
"study": {
"kind": "quiz",
"questions": [
 {"q": "Which phrase best describes the class of problems RL is designed to solve?",
  "choices": ["Fitting a function to labelled data",
              "Sequential optimal decisioning under uncertainty",
              "Clustering unlabeled observations",
              "Deterministic shortest-path search"],
  "answer": 1,
  "why": "RL targets stochastic control: random dynamics (uncertainty), an objective to maximise (optimal), and decisions repeated over time (sequential)."},
 {"q": "In the book's vocabulary, what is 'Stochastic Control'?",
  "choices": ["A branch of supervised learning",
              "The problem class; RL is one family of algorithms that solves it",
              "A synonym for Monte-Carlo simulation",
              "A method for choosing the discount factor"],
  "answer": 1,
  "why": "The book is careful to separate the problem (stochastic control) from the algorithms (RL, and also Dynamic Programming)."},
 {"q": "Why are these problems called 'dynamic' decision problems?",
  "choices": ["Because the reward function changes randomly",
              "Because they are solved with dynamic memory allocation",
              "Because the optimal decision must adapt as the random state evolves over time",
              "Because the action space is continuous"],
  "answer": 2,
  "why": "Sequential/dynamic means decisions are re-made as circumstances change; the optimal action is not static."},
 {"q": "How does RL differ from supervised learning in its objective?",
  "choices": ["RL minimises a fitting error; supervised learning maximises reward",
              "RL learns behaviour that maximises an objective; supervised learning minimises a fitting error to given data",
              "They have the same objective but different data formats",
              "RL never uses data"],
  "answer": 1,
  "why": "The book summarises it as: supervised/unsupervised learning are about minimisation, RL is about maximisation of a well-defined objective."},
 {"q": "Which two concepts does the book say underlie almost everything in RL?",
  "choices": ["Backpropagation and dropout",
              "The Bellman Optimality Equation and Generalized Policy Iteration",
              "Gradient boosting and bagging",
              "Black-Scholes and CAPM"],
  "answer": 1,
  "why": "These two theory concepts are emphasised throughout the book, even for the most advanced algorithms."},
],
},
})

# ---------------------------------------------------------------- 1.5 return
TOPICS.append({
"title": "1.5 The MDP Loop and the Return",
"lesson": r"""
# The MDP Loop and the Return

> Book §1.5–1.6 (pp. 22–25).

## Agent and Environment

A **Markov Decision Process (MDP)** describes a time-sequenced loop between two
parties:

```text
            action A_t
   ┌────────────────────────────┐
   │                            ▼
 Agent                     Environment
   ▲                            │
   └────────────────────────────┘
      state S_{t+1}, reward R_{t+1}
```

* The **Agent** is an algorithm — it decides.
* The **Environment** is an abstract source of uncertain outcomes: a market
  serving random prices, customers serving random demand, a chess opponent
  serving moves.

At each time step *t* the agent observes a **State** `S_t` (any data type, as
rich as we like) and a numerical **Reward** `R_t`. It responds with an
**Action** `A_t`. The environment then advances time to *t+1* and serves the
next random state and reward.

### Analogy: a video game

You (agent) look at the screen (state), press a button (action), and the game
(environment) updates the screen and your score (next state, reward). The game
has its own rules you don't fully know — maybe enemies move randomly. Your goal
is not the points from *this* button press but your **final score**.

That distinction — immediate reward vs. total future reward — is the heart of
RL. A move that loses points now (sacrificing a piece, paying a transaction
cost, holding inventory overnight) can be the best move overall.

## The Markov property (preview)

In plain words: **the present tells you everything you need about the future.**
A chess position is Markov — how the pieces got there does not matter for what
happens next. A single photo of a moving ball is *not* Markov (you can't tell
its direction); two photos, or position + velocity, are.

The state is assumed **Markov**:

* the next state/reward depends only on the *current* state (and action);
* the current state encapsulates everything relevant from the history;
* the current state is a *sufficient statistic* of the future.

Chapter 3 makes this precise and shows how to *engineer* a Markov state.

## The notation

```text
states    S_t ∈ 𝒮        actions  A_t ∈ 𝒜        rewards  R_t ∈ 𝒟 ⊂ ℝ

transition probabilities
    p(r, s' | s, a) = P[ R_{t+1} = r, S_{t+1} = s' | S_t = s, A_t = a ]
```

Notice the joint probability over *(reward, next state)*: the reward is
generated together with the transition, not separately.

## The Return

The agent wants to maximise *accumulated* future reward, but a reward now is
usually worth more than the same reward later. The **discount factor**
`γ ∈ [0, 1]` encodes that preference:

```text
G_t = R_{t+1} + γ·R_{t+2} + γ²·R_{t+3} + …  =  Σ_{k≥0} γ^k · R_{t+k+1}
```

* `γ = 0` is **myopic**: the return is just the next reward.
* `γ = 1` is **far-sighted**: every future reward counts fully (only safe when
  episodes end, otherwise the sum can diverge).
* In finance, `γ = 1/(1+r)` for a per-period interest rate `r` — discounting
  *is* the time value of money.

### Analogy: money in the bank

`γ` works like interest in reverse. With 5% interest, $100 a year from now is
worth only about $95 today, because $95 today would grow to $100. A reward `k`
steps away is worth `γ^k` of a reward now. With `γ = 0.9` a reward 10 steps out
counts about 35%, and 50 steps out about 0.5%. **`γ` sets how far ahead the
agent "sees":** a handy rule of thumb is an effective horizon of `1/(1−γ)` steps
(10 steps for γ = 0.9, 100 for γ = 0.99).

### The recursive form — the most useful identity in this course

Factor `γ` out of everything after the first reward:

```text
G_t = R_{t+1} + γ·(R_{t+2} + γ·R_{t+3} + …) = R_{t+1} + γ·G_{t+1}
```

So the returns of an entire episode can be computed **backwards in one pass**:
start with `G = 0` after the last reward and repeatedly apply
`G ← R + γ·G`. This tiny recursion is the seed of the Bellman equation.

### Worked example

Rewards `R_1, R_2, R_3 = 1, 0, 2` with `γ = 0.5`:

```text
G_2 = R_3                 = 2
G_1 = R_2 + 0.5·G_2       = 0 + 1   = 1
G_0 = R_1 + 0.5·G_1       = 1 + 0.5 = 1.5
check: 1 + 0.5·0 + 0.25·2 = 1.5 ✓
```

## Policy and goal

A (deterministic) **policy** `π : 𝒮 → 𝒜` maps states to actions. The goal is
a policy maximising `E[G_t | S_t = s]` for **every** state `s`. Later we allow
stochastic policies that output a distribution over actions.

## Real problems that fit

Self-driving (state: location, velocity, sensor data; actions: steer,
accelerate, brake; reward: comfort + safety − elapsed time), chess, warehouse
logistics, robot locomotion, **portfolio management** (actions are trades,
reward is investment gain), game strategy, elections. Reward design is part of
modelling: "−1 per time step" turns *maximise reward* into *minimise time*.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement the return of a reward sequence, both directly and with the backward recursion.

1. `discounted_return(rewards, gamma)` — `rewards` is the list `[R_{t+1}, R_{t+2}, …]`.
   Return `G_t = Σ_k gamma**k * rewards[k]`. An empty list has return `0.0`.

2. `returns_from_each_step(rewards, gamma)` — return the list `[G_0, G_1, …, G_{T-1}]`,
   where `G_i` is the return seen from step `i` (i.e. of `rewards[i:]`).
   Compute it in ONE backward pass using `G_t = R_{t+1} + gamma * G_{t+1}` — not by
   calling `discounted_return` on every suffix.

3. `gamma_from_rate(r)` — the per-period discount factor for interest rate `r`: `1 / (1 + r)`.

Raise `ValueError` if `gamma` is outside `[0, 1]` in both return functions.
""",
"starter": """
from typing import List, Sequence

def discounted_return(rewards: Sequence[float], gamma: float) -> float:
    # G_t = R_{t+1} + gamma*R_{t+2} + gamma^2*R_{t+3} + ...
    raise NotImplementedError

def returns_from_each_step(rewards: Sequence[float], gamma: float) -> List[float]:
    # One backward pass: G = R + gamma * G
    raise NotImplementedError

def gamma_from_rate(r: float) -> float:
    raise NotImplementedError
""",
"answer": """
from typing import List, Sequence

def _check_gamma(gamma: float) -> None:
    if not 0.0 <= gamma <= 1.0:
        raise ValueError(f"gamma must be in [0, 1], got {gamma}")

def discounted_return(rewards: Sequence[float], gamma: float) -> float:
    _check_gamma(gamma)
    total, weight = 0.0, 1.0
    for r in rewards:
        total += weight * r
        weight *= gamma
    return total

def returns_from_each_step(rewards: Sequence[float], gamma: float) -> List[float]:
    _check_gamma(gamma)
    out = [0.0] * len(rewards)
    g = 0.0
    for i in range(len(rewards) - 1, -1, -1):
        g = rewards[i] + gamma * g
        out[i] = g
    return out

def gamma_from_rate(r: float) -> float:
    return 1.0 / (1.0 + r)
""",
"tests": [
"""
assert discounted_return([], 0.9) == 0.0
assert abs(discounted_return([1, 0, 2], 0.5) - 1.5) < 1e-12
assert abs(discounted_return([5, 5, 5], 0.0) - 5.0) < 1e-12      # myopic
assert abs(discounted_return([1, 1, 1, 1], 1.0) - 4.0) < 1e-12   # far-sighted
""",
"""
g = returns_from_each_step([1, 0, 2], 0.5)
assert all(abs(a - b) < 1e-12 for a, b in zip(g, [1.5, 1.0, 2.0])), g
assert returns_from_each_step([], 0.9) == []
""",
"""
import random
rng = random.Random(7)
rs = [rng.uniform(-3, 3) for _ in range(40)]
gs = returns_from_each_step(rs, 0.93)
for i in range(len(rs)):
    assert abs(gs[i] - discounted_return(rs[i:], 0.93)) < 1e-9
    if i + 1 < len(rs):
        assert abs(gs[i] - (rs[i] + 0.93 * gs[i + 1])) < 1e-9   # the recursion
""",
"""
for bad in (-0.1, 1.5):
    for fn in (discounted_return, returns_from_each_step):
        try:
            fn([1.0], bad)
        except ValueError:
            pass
        else:
            raise AssertionError("gamma outside [0,1] must raise ValueError")
assert abs(gamma_from_rate(0.05) - 1 / 1.05) < 1e-12
""",
"""
# One pass: must not call discounted_return on every suffix.
import time
big = [1.0] * 200000
t0 = time.time(); returns_from_each_step(big, 0.99); assert time.time() - t0 < 1.0
""",
],
"hint": "Walk the rewards from the end: keep a running g, update g = r + gamma*g, and store it at that index.",
},
})

# ---------------------------------------------------------------- 1.7 hard
TOPICS.append({
"title": "1.7 Why Solving MDPs Is Hard",
"lesson": r"""
# Why Solving MDPs Is Hard

> Book §1.7 (pp. 25–26).

**Solving** an MDP means finding an optimal policy with an algorithm. The book
lists four distinct sources of difficulty. Keep them separate in your head —
each one motivates a different family of techniques later in the book.

## 1. Size and complexity of the spaces

State spaces are often enormous (many variables) or structurally complex
(elaborate data types); action spaces can be too. Enumerating them in a table
becomes computationally intractable.
→ *Answered by function approximation* (Chapter 6) and policy-gradient
methods for large action spaces (Chapter 14).

## 2. No direct feedback on the "correct" action

Unlike supervised learning there is **no label** saying which action was right.
The only signal is a reward:

* A large reward might be luck — or there might be an even larger reward if you
  try again.
* A small reward does not say *which* other action would have been better.

## 3. Delayed consequences (credit assignment)

Actions influence **future states**, which influence future actions and
rewards. The reward for a brilliant chess move may arrive many moves later.
Which of the earlier actions deserves the credit? This *temporal credit
assignment* problem is why the Return and the Bellman recursion matter so much.

## 4. Unknown model of the environment

Often the agent does not know `p(r, s' | s, a)`. It must **learn the model (or
act without one) while also optimising** — two problems at once.
→ The divide between **planning** (model known: Dynamic Programming,
Chapters 5–6) and **learning** (model unknown or only sampled: RL,
Chapters 11–14).

## 5. Exploration vs exploitation

With many actions the agent must sometimes try untested ones (**explore**) to
discover "hidden gems", at the cost of wasting effort on "duds", instead of
repeating what has worked so far (**exploit**). Getting this balance right is
its own subject (Chapter 15, Multi-Armed Bandits).

## A finance lens

Consider an agent trading a single stock each day:

| Difficulty | How it shows up |
|---|---|
| Large spaces | state = prices, positions, signals, time; action = any trade size |
| No correct label | a profitable day may be luck; nobody tells you the right trade |
| Delayed consequences | inventory bought today is sold (or stuck) next week |
| Unknown model | the true return distribution is unknown and drifts |
| Exploration | testing a new strategy costs real money |

The book's promise: despite all this, "some clever mathematics" — value
functions and Bellman equations — makes real progress possible.
""",
"study": {
"kind": "essay",
"prompt": """
Pick a concrete financial decision problem (for example: executing a large sell order over a day,
or a market-maker quoting bid/ask prices). For that problem, explain each of the book's sources of
difficulty in solving an MDP — large state/action spaces, the lack of direct feedback on the correct
action, delayed consequences, an unknown environment model, and the exploration–exploitation trade-off.
For each, give a specific example of how it shows up in your problem, and say whether it calls for
planning (DP) or learning (RL) techniques.
""",
"answer": """
Example: selling 1,000,000 shares over one trading day.

Large spaces: the state includes time remaining, shares remaining, the order book (many price levels
with sizes), recent trades and volatility; the action is how many shares to sell now and at what price
(market vs limit) — far too many combinations to tabulate.

No direct feedback: after selling a block we observe the proceeds, but nobody tells us whether a smaller
or larger block would have been better; a good fill might just be a lucky moment of liquidity.

Delayed consequences: selling aggressively now pushes the price down (price impact), which lowers the
proceeds of every later sale; the cost of an action shows up over the rest of the day, so we must assign
credit across time.

Unknown model: we do not know the true price-impact function or how other traders react; it must be
estimated from data and it changes from day to day.

Exploration vs exploitation: to learn how the market responds to different slicing strategies we must
sometimes try untested schedules, which can cost money relative to the best known schedule.

If we assume a model of price dynamics and impact (e.g. a linear impact model), the problem can be
planned with dynamic programming / backward induction (this is the classical solution). Once the model
is unknown or too complex, we need learning — RL from a market simulator or real interaction.
""",
},
})

# ---------------------------------------------------------------- 1.8 bellman
TOPICS.append({
"title": "1.8 Value Functions and the Bellman Equations",
"lesson": r"""
# Value Functions and the Bellman Equations

> Book §1.8 (pp. 27–28). The single most important idea of the whole book.

## The Value Function of a policy

For a fixed (deterministic) policy `π`, the **Value Function** `V^π : 𝒮 → ℝ`
says how much return we expect from each state if we follow `π`:

```text
V^π(s) = E_{π,p}[ G_t | S_t = s ]          for all s ∈ 𝒮
```

The randomness comes from the environment's transitions `p`; the policy decides
which action is taken in each state we visit.

### Analogy: the house-price of a state

Think of `V(s)` as the **price tag of a situation**: how good is it to *be
here*, counting everything that will probably happen afterwards? Being one
move from checkmate has a high value even though you have not won yet. Holding
an empty store shelf the day before a busy Saturday has a low value even if
today's profit was fine.

A GPS gives a second analogy. The "value" of each intersection is minus the
remaining travel time to your destination. You never plan the whole trip at
once; at each corner you just ask *"which neighbour has the best remaining
time, plus the cost to get there?"* That one-step look-ahead using neighbours'
values is exactly the Bellman equation below.

## The recursion

Because `G_t = R_{t+1} + γ·G_{t+1}` (previous lesson), taking expectations
gives a relation between the value of `s` and the values of its successors:

```text
V^π(s) = Σ_{r, s'} p(r, s' | s, π(s)) · ( r + γ·V^π(s') )
```

Read it aloud: *in state s take action π(s); a random reward r and next state
s' arrive; the value of s is the expected immediate reward plus γ times the
value of wherever we land.* This is the **Bellman Equation** for `V^π`.

It turns a problem about infinite futures into a system of equations — one per
state — that only looks **one step ahead**.

## The Optimal Value Function

```text
V*(s) = max_π V^π(s)                         for all s ∈ 𝒮
```

It too has a recursion — the **Bellman Optimality Equation** — where the policy's
choice is replaced by the best action:

```text
V*(s) = max_a Σ_{r, s'} p(r, s' | s, a) · ( r + γ·V*(s') )
```

A theorem (Chapter 4) guarantees an **optimal policy** `π*` exists with
`V^{π*}(s) = V*(s)` for every state, and the proof is constructive: once you
have `V*`, act greedily —

```text
π*(s) = argmax_a Σ_{r,s'} p(r, s' | s, a) · ( r + γ·V*(s') )
```

## Prediction vs Control

| Problem | Compute | Analogy |
|---|---|---|
| **Prediction** | `V^π` for a given `π` | statistical estimation of expected returns |
| **Control** | `V*` and `π*` | steering to the best possible returns |

Prediction is usually a stepping stone toward control.

## Planning (DP) vs Learning (RL)

* **Dynamic Programming** assumes `p` is known and *plans*: it reasons about
  probabilistic futures using the Bellman equations without interacting with
  the world.
* **Reinforcement Learning** does not have `p` (or has only a **sampling
  model** — a simulator that produces next state and reward but no explicit
  probabilities). It *learns* from `(state, reward)` experience by trial and
  error.

Most practical RL learns from simulators. Modern progress comes from more
efficient ways to learn `V*` and better approximations of it — with deep neural
networks this is "Deep RL". In continuous time the Bellman equation becomes the
**Hamilton–Jacobi–Bellman (HJB)** equation (Appendix D).

## Solving the equation by repeated backups — a preview

If `V` is any guess, applying the right-hand side once gives a better guess:

```text
V_new(s) = Σ_{r,s'} p(r, s' | s, π(s)) · ( r + γ·V_old(s') )
```

One application is a **Bellman backup**. Repeating it from `V = 0` converges
to `V^π` when `γ < 1` (Chapter 5 proves why: the backup is a *contraction*).
Doing the same with `max_a` converges to `V*`. You will implement both now, in
plain Python, on a tiny MDP.

### Data format used in the exercise

```python
# p[state][action] = list of (probability, reward, next_state)
p = {
  "low":  {"wait": [(1.0, 0.0, "low")],
           "work": [(0.8, 1.0, "high"), (0.2, 1.0, "low")]},
  "high": {"wait": [(1.0, 2.0, "high")],
           "work": [(1.0, 3.0, "high")]},
}
```

A state that does not appear as a key of `p` is **terminal**: its value is 0
and nothing happens after it.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement Bellman backups on a small tabular MDP given as
`p[state][action] = [(prob, reward, next_state), ...]`. States that are not keys of `p` are terminal
(value 0). A deterministic policy is a dict `policy[state] = action`.

1. `bellman_backup(V, policy, p, gamma)` → new dict over the non-terminal states of `p`:
   `V_new[s] = Σ prob * (reward + gamma * V(next))`, using action `policy[s]` and `V(next) = 0` for terminals
   (or any state missing from `V`).
2. `evaluate_policy(policy, p, gamma, tol=1e-10)` → start from all zeros and repeat `bellman_backup`
   until the largest absolute change is `< tol`; return the final dict.
3. `optimality_backup(V, p, gamma)` → like `bellman_backup` but taking `max` over actions.
4. `value_iteration(p, gamma, tol=1e-10)` → iterate `optimality_backup` from zeros to convergence; return `V*`.
5. `greedy_policy(V, p, gamma)` → `{s: argmax_a Σ prob*(reward + gamma*V(next))}`.
   Break ties by the action name that sorts first.
""",
"starter": """
from typing import Dict, List, Tuple, Hashable

Transitions = Dict[Hashable, Dict[str, List[Tuple[float, float, Hashable]]]]

def bellman_backup(V, policy, p: Transitions, gamma: float) -> Dict:
    raise NotImplementedError

def evaluate_policy(policy, p: Transitions, gamma: float, tol: float = 1e-10) -> Dict:
    raise NotImplementedError

def optimality_backup(V, p: Transitions, gamma: float) -> Dict:
    raise NotImplementedError

def value_iteration(p: Transitions, gamma: float, tol: float = 1e-10) -> Dict:
    raise NotImplementedError

def greedy_policy(V, p: Transitions, gamma: float) -> Dict:
    raise NotImplementedError
""",
"answer": """
from typing import Dict, List, Tuple, Hashable

Transitions = Dict[Hashable, Dict[str, List[Tuple[float, float, Hashable]]]]

def _q(V, p, s, a, gamma):
    return sum(prob * (r + gamma * V.get(s2, 0.0)) for prob, r, s2 in p[s][a])

def bellman_backup(V, policy, p, gamma):
    return {s: _q(V, p, s, policy[s], gamma) for s in p}

def _iterate(step, p, tol):
    V = {s: 0.0 for s in p}
    while True:
        V_new = step(V)
        if max(abs(V_new[s] - V[s]) for s in p) < tol:
            return V_new
        V = V_new

def evaluate_policy(policy, p, gamma, tol=1e-10):
    return _iterate(lambda V: bellman_backup(V, policy, p, gamma), p, tol)

def optimality_backup(V, p, gamma):
    return {s: max(_q(V, p, s, a, gamma) for a in p[s]) for s in p}

def value_iteration(p, gamma, tol=1e-10):
    return _iterate(lambda V: optimality_backup(V, p, gamma), p, tol)

def greedy_policy(V, p, gamma):
    out = {}
    for s in p:
        best = None
        for a in sorted(p[s]):
            q = _q(V, p, s, a, gamma)
            if best is None or q > best[0] + 1e-12:
                best = (q, a)
        out[s] = best[1]
    return out
""",
"tests": [
"""
p = {
  "low":  {"wait": [(1.0, 0.0, "low")],
           "work": [(0.8, 1.0, "high"), (0.2, 1.0, "low")]},
  "high": {"wait": [(1.0, 2.0, "high")],
           "work": [(1.0, 3.0, "high")]},
}
V0 = {"low": 0.0, "high": 0.0}
b = bellman_backup(V0, {"low": "work", "high": "wait"}, p, 0.9)
assert abs(b["low"] - 1.0) < 1e-12 and abs(b["high"] - 2.0) < 1e-12, b
""",
"""
p = {
  "low":  {"wait": [(1.0, 0.0, "low")],
           "work": [(0.8, 1.0, "high"), (0.2, 1.0, "low")]},
  "high": {"wait": [(1.0, 2.0, "high")],
           "work": [(1.0, 3.0, "high")]},
}
g = 0.9
V = evaluate_policy({"low": "work", "high": "wait"}, p, g)
# Closed form: V(high) = 2/(1-g); V(low) = (1 + g*0.8*V(high)) / (1 - g*0.2)
vh = 2 / (1 - g); vl = (1 + g * 0.8 * vh) / (1 - g * 0.2)
assert abs(V["high"] - vh) < 1e-6 and abs(V["low"] - vl) < 1e-6, V
""",
"""
p = {
  "low":  {"wait": [(1.0, 0.0, "low")],
           "work": [(0.8, 1.0, "high"), (0.2, 1.0, "low")]},
  "high": {"wait": [(1.0, 2.0, "high")],
           "work": [(1.0, 3.0, "high")]},
}
g = 0.9
Vs = value_iteration(p, g)
assert abs(Vs["high"] - 30.0) < 1e-6, Vs           # 3 / (1 - 0.9)
pi = greedy_policy(Vs, p, g)
assert pi == {"low": "work", "high": "work"}, pi
# The optimal policy's value equals V*
Vpi = evaluate_policy(pi, p, g)
assert all(abs(Vpi[s] - Vs[s]) < 1e-6 for s in p)
""",
"""
# Terminal states (not keys of p) contribute value 0; gamma = 1 works for episodic problems.
p = {"start": {"go": [(0.5, 10.0, "win"), (0.5, -2.0, "lose")],
               "stay": [(1.0, 1.0, "done")]}}
V = value_iteration(p, 1.0)
assert abs(V["start"] - 4.0) < 1e-9, V
assert greedy_policy(V, p, 1.0) == {"start": "go"}
# Ties break alphabetically
p2 = {"s": {"b": [(1.0, 1.0, "t")], "a": [(1.0, 1.0, "t")]}}
assert greedy_policy({"s": 0.0}, p2, 0.9) == {"s": "a"}
""",
],
"hint": "Write one helper q(V, s, a) = sum(prob * (r + gamma * V.get(next, 0))) — every function is built from it.",
},
})
