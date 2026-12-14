TOPICS = []

# ---------------------------------------------------------------- 3.1-3.2 process 1
TOPICS.append({
"title": "3.1 State and the Markov Property",
"lesson": r"""
# State and the Markov Property

> Book §3.1–3.2, Process 1 (pp. 59–61).

Chapter 3 deliberately drops the "decisioning" half of the book's slogan and
studies only **sequential uncertainty**: processes that evolve randomly with no
agent acting. Rewards come back in §3.8 and actions in Chapter 4. Learn the
foundation in the simplest setting first.

## Process, outcomes, and state

A **process** produces random outcomes at times `t = 0, 1, 2, …` (prices,
portfolio values). The **state** `S_t` is the process's *internal
representation* at time `t`, the thing that drives what happens next. The
outcome you care about (say, the price) should be readable from the state, but
the state may contain more.

### Analogy: a weather forecaster's notebook

The forecaster's notebook holds whatever is needed to forecast tomorrow:
today's pressure, temperature, wind. That page is the **state**. Tomorrow's
weather report is the **outcome**. A good notebook page lets you forecast
without re-reading every page before it.

## The Markov property

```text
P[S_{t+1} | S_t, S_{t-1}, …, S_0] = P[S_{t+1} | S_t]
```

*"The future is independent of the past, given the present."* If the state
satisfies this, all history is **compressed** into `S_t`. That is what makes the
maths simple and the computation tractable. Nearly every algorithm in the book
assumes it.

## Process 1: a mean-reverting stock

Toy rules: integer prices, each step moves `+1` or `−1`. The probability of an
up-move is a **logistic** function of the gap to a reference level `L`:

```text
P[X_{t+1} = X_t + 1] = 1 / (1 + e^{−α₁ (L − X_t)})
```

* Below `L` (gap > 0): up-move probability above ½, so price is pulled up.
* Above `L`: pulled down. At `X_t = L`: exactly ½.
* `α₁ ≥ 0` is the **pull strength**. With `α₁ = 0` it is a fair coin (a pure
  random walk). Larger `α₁` gives a sharper, more S-shaped pull.

This is **mean reversion**, the tendency of some prices (interest rates, spreads
between related stocks) to drift back toward a typical level. Pairs trading is
built on it.

Here the state can simply be `S_t = X_t`, because the up-probability depends
only on the current price. So Process 1 is Markov with the obvious state.

### Analogy: a dog on an elastic leash

The owner stands at `L`. The dog wanders randomly, but the farther it gets the
harder the leash pulls it back. `α₁` is the stiffness of the leash.

## Simulating with a generator

```python
def simulation(process, start_state):
    state = start_state
    while True:
        yield state
        state = process.next_state(state)
```

An infinite stream of states. The caller takes as many as needed with
`itertools.islice`, the iterator pattern from Chapter 2. The book separates
*how the process moves* (`next_state`) from *how we run it* (`simulation`).
That separation of the dynamics from the start state is formalised in §3.3.

## Seeing mean reversion

Run many traces from a price far above `L` and look at the *average* price over
time: it decays toward `L`. Look at the **terminal distribution** (prices at
`T = 100` over 1000 traces): with strong pull it is tightly concentrated around
`L`. A pure random walk (`α₁ = 0`) spreads out like `√T` instead.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement Process 1 and its simulator, with an explicit random generator for reproducibility.

1. `Process1(level, alpha1=0.25)`, a frozen dataclass with a nested frozen dataclass `State(price: int)`.
   * `up_prob(state)` → `1 / (1 + exp(-alpha1 * (level - price)))`.
   * `next_state(state, rng)` → `State(price + 1)` if `rng.random() < up_prob(state)`, else `State(price - 1)`.
2. `simulation(process, start_state, rng)` → an infinite generator: `start_state`, then each next state.
3. `price_traces(process, start_price, time_steps, num_traces, seed)` → list of `num_traces` lists.
   Each inner list holds `time_steps + 1` prices. Use one `random.Random(seed)` for all traces, and `itertools.islice`.
4. `mean_path(traces)` → the average price at each time index.
""",
"starter": """
import itertools, math, random
from dataclasses import dataclass
from typing import Iterator, List

@dataclass(frozen=True)
class Process1:
    @dataclass(frozen=True)
    class State:
        price: int

    level: int
    alpha1: float = 0.25

    def up_prob(self, state: "Process1.State") -> float:
        raise NotImplementedError

    def next_state(self, state, rng: random.Random):
        raise NotImplementedError

def simulation(process, start_state, rng) -> Iterator:
    raise NotImplementedError

def price_traces(process, start_price: int, time_steps: int, num_traces: int, seed: int) -> List[List[int]]:
    raise NotImplementedError

def mean_path(traces: List[List[int]]) -> List[float]:
    raise NotImplementedError
""",
"answer": """
import itertools, math, random
from dataclasses import dataclass
from typing import Iterator, List

@dataclass(frozen=True)
class Process1:
    @dataclass(frozen=True)
    class State:
        price: int

    level: int
    alpha1: float = 0.25

    def up_prob(self, state: "Process1.State") -> float:
        return 1.0 / (1.0 + math.exp(-self.alpha1 * (self.level - state.price)))

    def next_state(self, state, rng: random.Random):
        up = rng.random() < self.up_prob(state)
        return Process1.State(state.price + (1 if up else -1))

def simulation(process, start_state, rng) -> Iterator:
    state = start_state
    while True:
        yield state
        state = process.next_state(state, rng)

def price_traces(process, start_price: int, time_steps: int, num_traces: int, seed: int) -> List[List[int]]:
    rng = random.Random(seed)
    start = Process1.State(start_price)
    return [[s.price for s in itertools.islice(simulation(process, start, rng), time_steps + 1)]
            for _ in range(num_traces)]

def mean_path(traces: List[List[int]]) -> List[float]:
    n = len(traces)
    return [sum(tr[t] for tr in traces) / n for t in range(len(traces[0]))]
""",
"tests": [
"""
import math
p = Process1(level=100, alpha1=0.25)
S = Process1.State
assert abs(p.up_prob(S(100)) - 0.5) < 1e-12
assert abs(p.up_prob(S(96)) - 1 / (1 + math.exp(-1.0))) < 1e-12       # 4 below the level
assert abs(p.up_prob(S(104)) + p.up_prob(S(96)) - 1.0) < 1e-12        # symmetric pull
assert abs(Process1(100, 0.0).up_prob(S(50)) - 0.5) < 1e-12           # alpha=0: fair coin
""",
"""
import random, itertools
p = Process1(level=100)
s = Process1.State(100)
class R:
    def __init__(self, u): self.u = u
    def random(self): return self.u
assert p.next_state(s, R(0.1)) == Process1.State(101)
assert p.next_state(s, R(0.9)) == Process1.State(99)
first = list(itertools.islice(simulation(p, s, random.Random(0)), 4))
assert first[0] == s and len(first) == 4
assert all(abs(a.price - b.price) == 1 for a, b in zip(first, first[1:]))
""",
"""
tr = price_traces(Process1(level=100, alpha1=0.25), 130, 100, 300, seed=1)
assert len(tr) == 300 and all(len(t) == 101 and t[0] == 130 for t in tr)
m = mean_path(tr)
assert m[0] == 130 and m[100] < 106, m[100]          # reverted most of the way to 100
assert m[10] > m[50] > m[100] - 1                     # roughly monotone decay
again = price_traces(Process1(level=100, alpha1=0.25), 130, 100, 300, seed=1)
assert again == tr
""",
"""
# Stronger pull concentrates the terminal distribution; a random walk spreads out.
import statistics
def terminal_sd(alpha):
    tr = price_traces(Process1(level=100, alpha1=alpha), 100, 100, 400, seed=2)
    return statistics.pstdev(t[-1] for t in tr)
assert terminal_sd(1.0) < terminal_sd(0.1) < terminal_sd(0.0)
""",
],
"hint": "simulation is just: state = start; while True: yield state; state = process.next_state(state, rng).",
},
})

# ---------------------------------------------------------------- 3.2 processes 2, 3
TOPICS.append({
"title": "3.2 Making a State Markov - Processes 2 and 3",
"lesson": r"""
# Making a State Markov: Processes 2 and 3

> Book §3.2, Processes 2 and 3 (pp. 61–65).

The Markov property is not a fact about the world. It is a property of **how
you choose the state**. This lesson shows the key modelling trick of the whole
book: when the obvious state is not Markov, **augment it** with just enough
history.

## Process 2: reversal of the last move

```text
P[X_{t+1} = X_t + 1] = 0.5 · (1 − α₂ · (X_t − X_{t−1}))   for t > 0      (0.5 at t = 0)
```

After an up-move (`X_t − X_{t−1} = +1`) the up-probability is `0.5(1 − α₂)`.
After a down-move it is `0.5(1 + α₂)`. Moves tend to **reverse**, with
`α₂ ∈ [0, 1]` setting how strongly.

With `S_t = X_t` this is **not Markov**: the probability depends on `X_{t−1}`
too. Fix: let the state be the pair

```text
S_t = (X_t, X_t − X_{t−1})          S_0 = (X_0, Null)
```

Now everything needed for the next step is in `S_t`. Why keep `X_t` and not just
the last move? Because the last move alone *is* a Markov process (two states,
±1), but it can't tell you the **price**, which is what we care about. The rule
is **the simplest/minimal state that is Markov *and* still tells us what we
need.** The full history `(X_0, …, X_t)` is trivially Markov too, but it grows
without bound.

The book's code stores the last move as `is_prev_move_up: Optional[bool]`
(`None` at the start). A small map turns it into `−1, +1, 0`.

### Analogy: a tennis rally

To predict where the ball goes next, the ball's position alone isn't enough.
You need where it came from (its direction). Position + direction is the
Markov state.

## Process 3: reversal based on the *whole* history

Let `U_t` be the number of up-moves so far and `D_t` the number of down-moves.
The up-probability depends on the fraction of down-moves so far:

```text
P[up] = f( D_t / (U_t + D_t) ; α₃ )      (0.5 when t = 0)
f(x; α) = 1 / (1 + (1/x − 1)^α)            the "unit sigmoid" on [0, 1]
```

More past downs makes an up-move more likely. `f(½) = ½` always; `α₃` controls
steepness (α = 1 gives `f(x) = x`; α > 1 is S-shaped; α < 1 is an inverse
sigmoid). Edge case: if there were no down-moves yet (`x = 0`) the up-prob is
`f(0) = 0`, and with no up-moves (`x = 1`) it is `1`.

Here the price depends on the *entire* history of moves, yet the state can be
the tiny pair `S_t = (U_t, D_t)`. The counts summarise all of history that
matters, and the price is recoverable: `X_t = X_0 + U_t − D_t`. The price itself
is **not** part of the state.

### Analogy: a basketball free-throw coach

To guess whether the next shot goes in, the coach doesn't replay the whole
season. Just "made 70 of 100" (two counters) carries all the information.

## Takeaways

* The Markov property depends on the state you design.
* When the dynamics depend on the past, add the minimal summary of the past to
  the state: a previous value, a direction, counters, the time index.
* This trick returns constantly: options state includes time-to-expiry,
  inventory state includes on-order stock, trading state includes position.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement the two augmented-state processes.

1. `unit_sigmoid(x, alpha)` → `1 / (1 + (1/x - 1) ** alpha)` for `0 < x < 1`.
   Return `0.0` at `x == 0` and `1.0` at `x == 1`.
2. `Process2(alpha2=0.75)` with frozen `State(price: int, is_prev_move_up: Optional[bool])`.
   * `up_prob(state)` → `0.5` if `is_prev_move_up is None`. Otherwise `0.5 * (1 - alpha2)` after an up-move,
     and `0.5 * (1 + alpha2)` after a down-move.
   * `next_state(state, rng)` → a move up if `rng.random() < up_prob`. Record the direction in the new state.
3. `Process3(alpha3=1.0)` with frozen `State(num_up_moves: int, num_down_moves: int)`.
   * `up_prob(state)` → `0.5` if there are no moves yet, else `unit_sigmoid(D / (U + D), alpha3)`.
   * `next_state(state, rng)` → increment one counter.
   * `price(state, start_price)` → `start_price + U - D`.
4. `history_to_state3(prices)` → build the `Process3.State` for a list of prices. This shows that the
   counts summarise the history.
""",
"starter": """
import random
from dataclasses import dataclass
from typing import List, Optional

def unit_sigmoid(x: float, alpha: float) -> float:
    raise NotImplementedError

@dataclass(frozen=True)
class Process2:
    @dataclass(frozen=True)
    class State:
        price: int
        is_prev_move_up: Optional[bool]
    alpha2: float = 0.75

@dataclass(frozen=True)
class Process3:
    @dataclass(frozen=True)
    class State:
        num_up_moves: int
        num_down_moves: int
    alpha3: float = 1.0

def history_to_state3(prices: List[int]) -> "Process3.State":
    raise NotImplementedError
""",
"answer": """
import random
from dataclasses import dataclass
from typing import List, Optional

def unit_sigmoid(x: float, alpha: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return 1.0 / (1.0 + (1.0 / x - 1.0) ** alpha)

@dataclass(frozen=True)
class Process2:
    @dataclass(frozen=True)
    class State:
        price: int
        is_prev_move_up: Optional[bool]
    alpha2: float = 0.75

    def up_prob(self, state: "Process2.State") -> float:
        if state.is_prev_move_up is None:
            return 0.5
        return 0.5 * (1 - self.alpha2) if state.is_prev_move_up else 0.5 * (1 + self.alpha2)

    def next_state(self, state, rng) -> "Process2.State":
        up = rng.random() < self.up_prob(state)
        return Process2.State(state.price + (1 if up else -1), up)

@dataclass(frozen=True)
class Process3:
    @dataclass(frozen=True)
    class State:
        num_up_moves: int
        num_down_moves: int
    alpha3: float = 1.0

    def up_prob(self, state: "Process3.State") -> float:
        total = state.num_up_moves + state.num_down_moves
        if total == 0:
            return 0.5
        return unit_sigmoid(state.num_down_moves / total, self.alpha3)

    def next_state(self, state, rng) -> "Process3.State":
        up = rng.random() < self.up_prob(state)
        return Process3.State(state.num_up_moves + (1 if up else 0),
                              state.num_down_moves + (0 if up else 1))

    @staticmethod
    def price(state: "Process3.State", start_price: int) -> int:
        return start_price + state.num_up_moves - state.num_down_moves

def history_to_state3(prices: List[int]) -> "Process3.State":
    ups = sum(1 for a, b in zip(prices, prices[1:]) if b > a)
    downs = sum(1 for a, b in zip(prices, prices[1:]) if b < a)
    return Process3.State(ups, downs)
""",
"tests": [
"""
assert unit_sigmoid(0.5, 3.0) == 0.5 and unit_sigmoid(0.0, 2) == 0.0 and unit_sigmoid(1.0, 2) == 1.0
assert abs(unit_sigmoid(0.3, 1.0) - 0.3) < 1e-12                     # alpha=1 is the identity
assert unit_sigmoid(0.3, 3.0) < 0.3 < unit_sigmoid(0.3, 0.5)          # S-shape vs inverse sigmoid
""",
"""
P2, S2 = Process2(alpha2=0.75), Process2.State
assert P2.up_prob(S2(100, None)) == 0.5
assert abs(P2.up_prob(S2(100, True)) - 0.125) < 1e-12
assert abs(P2.up_prob(S2(100, False)) - 0.875) < 1e-12
class R:
    def __init__(self, u): self.u = u
    def random(self): return self.u
assert P2.next_state(S2(100, None), R(0.1)) == S2(101, True)
assert P2.next_state(S2(100, None), R(0.9)) == S2(99, False)
""",
"""
import random
# Reversal shows up empirically: after an up-move, the next move is down ~87.5% of the time
rng, s = random.Random(0), Process2.State(0, None)
after_up = downs = 0
for _ in range(20000):
    s2 = Process2(0.75).next_state(s, rng)
    if s.is_prev_move_up:
        after_up += 1
        downs += not s2.is_prev_move_up
    s = s2
assert abs(downs / after_up - 0.875) < 0.015
""",
"""
P3, S3 = Process3(alpha3=1.0), Process3.State
assert P3.up_prob(S3(0, 0)) == 0.5
assert abs(P3.up_prob(S3(1, 3)) - 0.75) < 1e-12        # 3 of 4 past moves were down
assert P3.up_prob(S3(2, 0)) == 0.0
prices = [100, 101, 102, 101, 100, 99, 100]
st = history_to_state3(prices)
assert st == S3(3, 3) and Process3.price(st, 100) == prices[-1]
import random
rng, s = random.Random(3), S3(0, 0)
for _ in range(50):
    s = P3.next_state(s, rng)
assert s.num_up_moves + s.num_down_moves == 50
""",
],
"hint": "Process 3's state is just two counters; the price is recovered as start_price + ups - downs.",
},
})

# ---------------------------------------------------------------- 3.3 formal MP
TOPICS.append({
"title": "3.3 Markov Processes Formally - Terminal States and Simulation",
"lesson": r"""
# Markov Processes, Formally: Terminal States and Simulation

> Book §3.3–3.4 (pp. 66–71).

## Definition (discrete time, countable states)

A **Markov Process** consists of:

* a countable **state space** `𝒮` and a subset `𝒯 ⊆ 𝒮` of **terminal states**;
* random states `S_0, S_1, …` with Markov transitions;
* **termination**: if `S_T ∈ 𝒯` the sequence stops at time `T`.

The **non-terminal** states are `𝒩 = 𝒮 − 𝒯`.

It is **time-homogeneous** if `P[S_{t+1} | S_t]` does not depend on `t`. Then the
whole dynamics is one function:

```text
𝒫 : 𝒩 × 𝒮 → [0, 1]      𝒫(s, s') = P[S_{t+1} = s' | S_t = s]      Σ_{s'} 𝒫(s, s') = 1
```

A process whose rules *do* change with time can always be made homogeneous by
putting `t` **into the state** (state = `(t, s)`): the augmentation trick again.
From now on "Markov Process" means discrete-time, time-homogeneous, countable.

## Rules vs. starting position

Two separate specifications:

* `𝒫`, the **rules of the game** (how pieces move);
* `μ : 𝒩 → [0, 1]`, the **start-state distribution** (where pieces start).

### Analogy: chess

The rulebook is short and fixed. You can start from the standard position or
from any legal puzzle position. Rules + starting position let you *play games*
(generate **sampling traces**), and the traces answer questions like *"what is
the probability of winning?"* or *"how long do games last?"* The code mirrors
this separation: `transition` (rules) and `simulate(start_state_distribution)`
(play).

## Terminal states vs absorbing states

Classical texts use **absorbing** states (`𝒫(s, s) = 1`, stuck forever). The
book instead marks states **explicitly** as terminal, because rewards and
decisions (coming next) need a crisp *"the episode is over"*. An absorbing state
is **not** terminal: time keeps ticking there.

* **Episodic**: every trace eventually terminates (games, an option with an
  expiry date).
* **Continuing**: traces can go on forever (the stock price examples).
* Fixed-horizon finance problems terminate at `t = T` by making time part of
  the state.

## The code design

```python
class State(ABC, Generic[S]):
    state: S
    def on_non_terminal(self, f, default):
        return f(self) if isinstance(self, NonTerminal) else default

@dataclass(frozen=True)
class Terminal(State[S]):  state: S

@dataclass(frozen=True)
class NonTerminal(State[S]): state: S
```

Wrapping states in `Terminal`/`NonTerminal` puts "is this the end?" into the
**type**. `transition` only accepts a `NonTerminal`, which is good because
asking for the next state of a finished game is meaningless.
`on_non_terminal(f, default)` computes something for any state, with a default
for terminals. It's handy for "value of a terminal state = 0".

```python
class MarkovProcess(ABC, Generic[S]):
    @abstractmethod
    def transition(self, state: NonTerminal[S]) -> Distribution[State[S]]: ...

    def simulate(self, start_state_distribution):
        state = start_state_distribution.sample()
        yield state
        while isinstance(state, NonTerminal):
            state = self.transition(state).sample()
            yield state
```

To model a process you only write `transition`. Simulation comes for free.

## Example for the exercise: gambler's ruin

You have `i` dollars and bet $1 on a coin that wins with probability `q`. You
stop at `0` (ruin) or at `N` (target). States `0..N`; terminal `{0, N}`. For a
fair coin, the classic result is **P[reach N from i] = i / N**. You will check
it by simulation.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement the State hierarchy, the MarkovProcess interface, and gambler's ruin.
A small `Categorical` is provided in the starter (`sample(rng)` takes an rng).

1. `State` (an abstract generic class) with method `on_non_terminal(f, default)`.
   `Terminal(state)` and `NonTerminal(state)` are frozen dataclasses subclassing it.
2. `MarkovProcess` (ABC) with abstract `transition(state: NonTerminal) -> Categorical`, and
   `simulate(start_distribution, rng)`. `simulate` yields states (wrapped), sampling with `rng`, and stops after
   yielding the first `Terminal`.
3. `GamblersRuin(target, win_prob)` subclasses `MarkovProcess` with plain-int states.
   `transition(NonTerminal(i))` returns a Categorical over `i + 1` and `i - 1`.
   Wrap a next state as `Terminal` when it is `0` or `target`, else as `NonTerminal`.
4. `estimate_win_prob(mp, start, n, seed)` → the fraction of `n` simulated traces from `NonTerminal(start)`
   that end at `Terminal(mp.target)`. Use `Constant` as the start distribution.
5. `steps_to_finish(mp, start, n, seed)` → the average number of transitions until termination.
""",
"starter": """
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Generic, Iterator, TypeVar

S = TypeVar("S")
X = TypeVar("X")

# ---- provided ----
class Categorical:
    def __init__(self, probs):
        self.probs = {k: v for k, v in probs.items() if v > 0}
    def sample(self, rng):
        u, acc = rng.random(), 0.0
        for x, p in self.probs.items():
            acc += p
            if u < acc:
                return x
        return x

@dataclass(frozen=True)
class Constant:
    value: object
    def sample(self, rng):
        return self.value
# ------------------

class State(ABC, Generic[S]):
    pass   # TODO: on_non_terminal

# TODO: Terminal, NonTerminal, MarkovProcess, GamblersRuin, estimate_win_prob, steps_to_finish
""",
"answer": """
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Generic, Iterator, TypeVar

S = TypeVar("S")
X = TypeVar("X")

class Categorical:
    def __init__(self, probs):
        self.probs = {k: v for k, v in probs.items() if v > 0}
    def sample(self, rng):
        u, acc = rng.random(), 0.0
        for x, p in self.probs.items():
            acc += p
            if u < acc:
                return x
        return x

@dataclass(frozen=True)
class Constant:
    value: object
    def sample(self, rng):
        return self.value

class State(ABC, Generic[S]):
    state: S

    def on_non_terminal(self, f: Callable[["NonTerminal[S]"], X], default: X) -> X:
        return f(self) if isinstance(self, NonTerminal) else default

@dataclass(frozen=True)
class Terminal(State[S]):
    state: S

@dataclass(frozen=True)
class NonTerminal(State[S]):
    state: S

class MarkovProcess(ABC, Generic[S]):
    @abstractmethod
    def transition(self, state: NonTerminal[S]) -> Categorical:
        ...

    def simulate(self, start_distribution, rng) -> Iterator[State[S]]:
        state = start_distribution.sample(rng)
        yield state
        while isinstance(state, NonTerminal):
            state = self.transition(state).sample(rng)
            yield state

class GamblersRuin(MarkovProcess[int]):
    def __init__(self, target: int, win_prob: float):
        self.target, self.win_prob = target, win_prob

    def _wrap(self, i: int) -> State[int]:
        return Terminal(i) if i in (0, self.target) else NonTerminal(i)

    def transition(self, state: NonTerminal[int]) -> Categorical:
        i = state.state
        return Categorical({self._wrap(i + 1): self.win_prob, self._wrap(i - 1): 1 - self.win_prob})

def estimate_win_prob(mp, start: int, n: int, seed: int) -> float:
    rng = random.Random(seed)
    wins = 0
    for _ in range(n):
        *_, final = mp.simulate(Constant(NonTerminal(start)), rng)
        wins += final == Terminal(mp.target)
    return wins / n

def steps_to_finish(mp, start: int, n: int, seed: int) -> float:
    rng = random.Random(seed)
    total = 0
    for _ in range(n):
        total += sum(1 for _ in mp.simulate(Constant(NonTerminal(start)), rng)) - 1
    return total / n
""",
"tests": [
"""
assert NonTerminal(3) == NonTerminal(3) and NonTerminal(3) != Terminal(3)
assert {NonTerminal(1): "x"}[NonTerminal(1)] == "x"
assert NonTerminal(4).on_non_terminal(lambda s: s.state * 10, 0) == 40
assert Terminal(4).on_non_terminal(lambda s: s.state * 10, 0) == 0
assert isinstance(Terminal(0), State) and isinstance(NonTerminal(0), State)
try:
    MarkovProcess()
except TypeError:
    pass
else:
    raise AssertionError("MarkovProcess must be abstract")
""",
"""
g = GamblersRuin(target=4, win_prob=0.5)
d = g.transition(NonTerminal(1)).probs
assert d == {NonTerminal(2): 0.5, Terminal(0): 0.5}, d
assert g.transition(NonTerminal(3)).probs == {Terminal(4): 0.5, NonTerminal(2): 0.5}
""",
"""
import random
g = GamblersRuin(target=5, win_prob=0.5)
trace = list(g.simulate(Constant(NonTerminal(2)), random.Random(1)))
assert trace[0] == NonTerminal(2)
assert isinstance(trace[-1], Terminal) and all(isinstance(s, NonTerminal) for s in trace[:-1])
""",
"""
g = GamblersRuin(target=10, win_prob=0.5)
for i in (2, 5, 8):
    assert abs(estimate_win_prob(g, i, 6000, seed=i) - i / 10) < 0.03
# fair game: expected duration is i * (N - i)
assert abs(steps_to_finish(g, 5, 4000, seed=0) - 25) < 1.5
# a slightly unfavourable coin makes ruin much more likely than i/N
assert estimate_win_prob(GamblersRuin(10, 0.45), 5, 6000, seed=1) < 0.35
""",
],
"hint": "simulate: sample the start, yield it, then while it is a NonTerminal: state = self.transition(state).sample(rng); yield state.",
},
})

# ---------------------------------------------------------------- 3.5 finite MP
TOPICS.append({
"title": "3.5 Finite Markov Processes and Transition Maps",
"lesson": r"""
# Finite Markov Processes and Transition Maps

> Book §3.5 (pp. 71–73).

When the state space is finite, `𝒮 = {s₁, …, sₙ}` with `m ≤ n` non-terminal
states, the transition function can be **written down as data**.

## Dense vs sparse

* **Dense**: an `m × n` matrix of probabilities. It's simple, but mostly zeros in
  practice, because each state can only reach a few others.
* **Sparse, curried**: view `𝒫 : 𝒩 × 𝒮 → [0,1]` as `𝒩 → (𝒮 → [0,1])`. That is a
  dictionary from each non-terminal state to the **distribution of next
  states** (only the reachable ones).

**Currying** turns a two-argument function into a function returning a
function. The outer `→` becomes a `Mapping`, and the inner one becomes a
`FiniteDistribution`.

```python
{
  "Rain": Categorical({"Rain": 0.3, "Nice": 0.7}),
  "Snow": Categorical({"Rain": 0.4, "Snow": 0.6}),
  "Nice": Categorical({"Rain": 0.2, "Snow": 0.3}),   # ← sums to 0.5!
}
```

Look closely at the book's weather example: the "Nice" row sums to **0.5**. The
book's `Categorical` silently normalises it to Rain 0.4 / Snow 0.6. In your own
code it is better to **validate and fail loudly**: an unnoticed modelling
typo is the worst kind of bug. Your exercise does that.

### Analogy: a board game's movement cards

Each square (state) has a card listing where you can move and with what odds.
The whole stack of cards is the transition map. Visualise it as a **directed
graph**: nodes are states, and arrows are labelled with probabilities.

## Implicit terminal states

The user writes a plain `{state: {next_state: prob}}` mapping. The class wraps
states automatically: **keys are non-terminal; any next state that is not a key
is terminal** (there's no row of where it goes next). It also keeps the ordered
list `non_terminal_states`, which fixes an indexing for matrices.

## Evolving a distribution

If `μ_t` is the distribution of the state at time `t` (a row vector over
states), then

```text
μ_{t+1}(s') = Σ_s μ_t(s) · 𝒫(s, s')            i.e.   μ_{t+1} = μ_t · P
```

Probability mass flows along the arrows. Mass that reaches a terminal state
**stays there**: it's done.

### Analogy: a crowd moving through rooms

Put 1000 people in the "Rain" room. Each minute, each person moves according to
the room's card. The *fraction* in each room after `k` minutes is `μ_k`. You
don't track individuals, only flows.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement a validated finite Markov process.

`FiniteMarkovProcess(transition_map)`, where `transition_map = {state: {next_state: prob}}`:
* Validate: every probability ≥ 0 and every row sums to 1 within `1e-9`. Otherwise raise `ValueError` naming the state.
* `non_terminal_states` → the keys, in insertion order.
* `terminal_states` → the next states that are not keys, in first-seen order.
* `is_terminal(s)`.
* `transition(s)` → the row dict for a non-terminal `s` (raise `ValueError` for a terminal).
* `transition_matrix()` → list of lists over non-terminal states only (rows: source, cols: destination).
* `step_distribution(mu)` → one step of `μ·P` over **all** states (`mu` is a dict).
  Terminal mass stays put. Omit zero entries.
* `distribution_after(mu, k)` → apply `step_distribution` `k` times.
* `__repr__` → one line per transition, formatted
  `"From State {s}: To {'Terminal State' if terminal else 'State'} {s2} with Probability {p:.3f}"`.
""",
"starter": """
from typing import Dict, Hashable, List, Mapping

class FiniteMarkovProcess:
    def __init__(self, transition_map: Mapping[Hashable, Mapping[Hashable, float]]):
        raise NotImplementedError
""",
"answer": """
from typing import Dict, Hashable, List, Mapping

class FiniteMarkovProcess:
    def __init__(self, transition_map: Mapping[Hashable, Mapping[Hashable, float]]):
        for s, row in transition_map.items():
            if any(p < 0 for p in row.values()):
                raise ValueError(f"negative probability from state {s!r}")
            total = sum(row.values())
            if abs(total - 1.0) > 1e-9:
                raise ValueError(f"probabilities from state {s!r} sum to {total}, not 1")
        self._map = {s: dict(row) for s, row in transition_map.items()}
        self.non_terminal_states = list(self._map)
        seen = []
        for row in self._map.values():
            for s2 in row:
                if s2 not in self._map and s2 not in seen:
                    seen.append(s2)
        self.terminal_states = seen

    def is_terminal(self, s) -> bool:
        return s not in self._map

    def transition(self, s) -> Dict:
        if self.is_terminal(s):
            raise ValueError(f"{s!r} is terminal")
        return self._map[s]

    def transition_matrix(self) -> List[List[float]]:
        return [[self._map[s].get(t, 0.0) for t in self.non_terminal_states]
                for s in self.non_terminal_states]

    def step_distribution(self, mu: Mapping) -> Dict:
        out: Dict = {}
        for s, m in mu.items():
            if m == 0:
                continue
            if self.is_terminal(s):
                out[s] = out.get(s, 0.0) + m
            else:
                for s2, p in self._map[s].items():
                    out[s2] = out.get(s2, 0.0) + m * p
        return {s: m for s, m in out.items() if m != 0}

    def distribution_after(self, mu: Mapping, k: int) -> Dict:
        for _ in range(k):
            mu = self.step_distribution(mu)
        return dict(mu)

    def __repr__(self) -> str:
        lines = []
        for s, row in self._map.items():
            for s2, p in row.items():
                kind = "Terminal State" if self.is_terminal(s2) else "State"
                lines.append(f"From State {s}: To {kind} {s2} with Probability {p:.3f}")
        return "\\n".join(lines)
""",
"tests": [
"""
bad = {"Rain": {"Rain": 0.3, "Nice": 0.7}, "Snow": {"Rain": 0.4, "Snow": 0.6}, "Nice": {"Rain": 0.2, "Snow": 0.3}}
try:
    FiniteMarkovProcess(bad)
except ValueError as e:
    assert "Nice" in str(e)
else:
    raise AssertionError("the book's 'Nice' row sums to 0.5 and must be rejected")
try:
    FiniteMarkovProcess({"a": {"a": 1.5, "b": -0.5}})
except ValueError:
    pass
else:
    raise AssertionError("negative probabilities must be rejected")
""",
"""
w = FiniteMarkovProcess({"Rain": {"Rain": 0.3, "Nice": 0.7},
                         "Snow": {"Rain": 0.4, "Snow": 0.6},
                         "Nice": {"Rain": 0.4, "Snow": 0.6}})
assert w.non_terminal_states == ["Rain", "Snow", "Nice"] and w.terminal_states == []
assert w.transition_matrix() == [[0.3, 0.0, 0.7], [0.4, 0.6, 0.0], [0.4, 0.6, 0.0]]
d1 = w.step_distribution({"Rain": 1.0})
assert abs(d1["Rain"] - 0.3) < 1e-12 and abs(d1["Nice"] - 0.7) < 1e-12 and "Snow" not in d1
d2 = w.distribution_after({"Rain": 1.0}, 2)
assert abs(d2["Rain"] - (0.3 * 0.3 + 0.7 * 0.4)) < 1e-12 and abs(sum(d2.values()) - 1) < 1e-12
""",
"""
g = FiniteMarkovProcess({1: {0: 0.5, 2: 0.5}, 2: {1: 0.5, 3: 0.5}})
assert g.terminal_states == [0, 3] and g.is_terminal(0) and not g.is_terminal(1)
try:
    g.transition(3)
except ValueError:
    pass
else:
    raise AssertionError("transition of a terminal must raise")
far = g.distribution_after({1: 1.0}, 200)
assert abs(far.get(0, 0) - 2 / 3) < 1e-9 and abs(far.get(3, 0) - 1 / 3) < 1e-9   # gambler's ruin, i/N
assert abs(sum(far.values()) - 1) < 1e-9
""",
"""
g = FiniteMarkovProcess({1: {0: 0.25, 2: 0.75}, 2: {1: 1.0}})
lines = repr(g).splitlines()
assert lines[0] == "From State 1: To Terminal State 0 with Probability 0.250", lines
assert lines[1] == "From State 1: To State 2 with Probability 0.750"
assert lines[2] == "From State 2: To State 1 with Probability 1.000"
""",
],
"hint": "step_distribution: for each state with mass m, terminal → keep m there; otherwise spread m * p to each next state.",
},
})

# ---------------------------------------------------------------- 3.6 inventory MP
TOPICS.append({
"title": "3.6 The Simple Inventory Markov Process",
"lesson": r"""
# The Simple Inventory Markov Process

> Book §3.6 (pp. 73–76). This example runs through chapters 3–5. Know it cold.

## The story

You manage a bicycle store with room for at most `C` bikes.

* Daily demand is random, **Poisson(λ)**: `f(i) = e^{−λ} λ^i / i!` for `i = 0, 1, 2, …`.
  `F(i) = f(0) + … + f(i)` is the cumulative distribution.
* Each evening at 6 pm you may order bikes. They arrive **36 hours later**, at
  6 am the day after tomorrow. That's a lead time of one extra day.

### Timeline of one day

```text
6pm  observe state (α, β), order C − (α + β) bikes
6am  yesterday's order (β) arrives
8am  store opens; random demand i; sell min(i, α + β)
6pm  observe the next state
```

## The state

```text
α = on-hand inventory at 6pm        β = on-order inventory (arrives tomorrow 6am)
```

Why both? Tomorrow's stock depends on what's on the truck. The pair `(α, β)` is
the **minimal Markov state**, and the lead time forces us to remember the order
in transit (the augmentation trick once more).

**Policy (fixed for now):** order up to capacity, `C − (α + β)` (never negative
in steady state). Because the policy is fixed, there is no decision left and this
is a plain Markov *process*. Chapter 4 lets the order quantity vary.

States: all `(α, β)` with `α, β ≥ 0` and `α + β ≤ C`. There are `(C+1)(C+2)/2`
of them.

## Transitions

Let `ip = α + β` (the **inventory position**). At store opening you have `ip`
bikes. The new on-order is the order just placed, `C − ip`. With demand `i`:

```text
next state = (ip − i, C − ip)          with probability f(i)            for i = 0 … ip−1
next state = (0,      C − ip)          with probability 1 − F(ip − 1)    (demand ≥ ip: sold out)
```

The last line lumps **infinitely many** demand values (`ip, ip+1, …`) into one
outcome, because selling out leaves the shelf empty no matter how many customers
were turned away. (Their *cost* will matter in the reward lesson.)

### Worked check (C = 2, λ = 1)

`f(0) = f(1) = e^{−1} ≈ 0.368`, `1 − F(1) ≈ 0.264`. From `(0, 2)`, `ip = 2`:
to `(2,0)` 0.368, `(1,0)` 0.368, `(0,0)` 0.264. These are exactly the book's
printed numbers.

### Analogy: a water tank with a delayed tap

The tank (shelf) drains randomly (customers). You can open a tap, but the water
takes a day to arrive through a long pipe. The state must include what's
already in the pipe (β), not just what's in the tank (α).

## Computing Poisson without scipy

```text
f(0) = e^{−λ}        f(i) = f(i−1) · λ / i
```

This recursion is stable and avoids big factorials. You'll need it, since the
course's Python runner has only the standard library.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Build the inventory Markov process from scratch.

1. `poisson_pmf(i, lam)` and `poisson_cdf(i, lam)` using the recursion `f(i) = f(i-1)*lam/i`.
   `poisson_cdf` of a negative `i` is `0.0`.
2. `inventory_states(capacity)` → list of `(alpha, beta)` tuples with `alpha + beta <= capacity`,
   ordered by alpha, then beta.
3. `inventory_transition_map(capacity, lam)` → `{(a, b): {(a2, b2): prob}}` following the lesson.
   Next states are `(ip - i, C - ip)` for `i < ip` with prob `f(i)`, plus `(0, C - ip)` with prob `1 - F(ip - 1)`.
4. `expected_sales(state, lam)` → expected bikes sold the next day: `E[min(demand, ip)]`
   (use `Σ_{i<ip} i·f(i) + ip·(1 - F(ip-1))`).
""",
"starter": """
import math
from typing import Dict, List, Tuple

def poisson_pmf(i: int, lam: float) -> float:
    raise NotImplementedError

def poisson_cdf(i: int, lam: float) -> float:
    raise NotImplementedError

def inventory_states(capacity: int) -> List[Tuple[int, int]]:
    raise NotImplementedError

def inventory_transition_map(capacity: int, lam: float) -> Dict:
    raise NotImplementedError

def expected_sales(state: Tuple[int, int], lam: float) -> float:
    raise NotImplementedError
""",
"answer": """
import math
from typing import Dict, List, Tuple

def poisson_pmf(i: int, lam: float) -> float:
    if i < 0:
        return 0.0
    p = math.exp(-lam)
    for k in range(1, i + 1):
        p *= lam / k
    return p

def poisson_cdf(i: int, lam: float) -> float:
    if i < 0:
        return 0.0
    p = total = math.exp(-lam)
    for k in range(1, i + 1):
        p *= lam / k
        total += p
    return total

def inventory_states(capacity: int) -> List[Tuple[int, int]]:
    return [(a, b) for a in range(capacity + 1) for b in range(capacity + 1 - a)]

def inventory_transition_map(capacity: int, lam: float) -> Dict:
    out = {}
    for a, b in inventory_states(capacity):
        ip = a + b
        b2 = capacity - ip
        row = {(ip - i, b2): poisson_pmf(i, lam) for i in range(ip)}
        row[(0, b2)] = row.get((0, b2), 0.0) + 1 - poisson_cdf(ip - 1, lam)
        out[(a, b)] = row
    return out

def expected_sales(state: Tuple[int, int], lam: float) -> float:
    ip = state[0] + state[1]
    return sum(i * poisson_pmf(i, lam) for i in range(ip)) + ip * (1 - poisson_cdf(ip - 1, lam))
""",
"tests": [
"""
import math
assert abs(poisson_pmf(0, 2.0) - math.exp(-2)) < 1e-15
assert abs(poisson_pmf(3, 2.0) - math.exp(-2) * 8 / 6) < 1e-15
assert abs(sum(poisson_pmf(i, 3.5) for i in range(60)) - 1) < 1e-12
assert poisson_cdf(-1, 1.0) == 0.0 and abs(poisson_cdf(2, 1.0) - 2.5 * math.exp(-1)) < 1e-15
""",
"""
assert inventory_states(2) == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (2, 0)]
assert all(len(inventory_states(c)) == (c + 1) * (c + 2) // 2 for c in range(6))
""",
"""
P = inventory_transition_map(2, 1.0)
r = lambda d: {k: round(v, 3) for k, v in d.items()}
assert r(P[(0, 0)]) == {(0, 2): 1.0}
assert r(P[(0, 1)]) == {(1, 1): 0.368, (0, 1): 0.632}
assert r(P[(0, 2)]) == {(2, 0): 0.368, (1, 0): 0.368, (0, 0): 0.264}
assert r(P[(2, 0)]) == {(2, 0): 0.368, (1, 0): 0.368, (0, 0): 0.264}
""",
"""
for C, lam in ((2, 1.0), (5, 2.5), (8, 0.7)):
    P = inventory_transition_map(C, lam)
    assert sorted(P) == sorted(inventory_states(C))
    for s, row in P.items():
        assert abs(sum(row.values()) - 1) < 1e-12
        assert all(nxt in P for nxt in row)                 # closed: no terminal states
        assert all(nxt[1] == C - sum(s) for nxt in row)     # new on-order = order just placed
assert expected_sales((0, 0), 1.0) == 0.0
import math
assert abs(expected_sales((0, 1), 1.0) - (1 - math.exp(-1))) < 1e-12   # E[min(D,1)] = P[D>=1]
assert abs(expected_sales((40, 0), 3.0) - 3.0) < 1e-9                    # huge stock: sell the mean
""",
],
"hint": "For each state: ip = a+b; row = {(ip-i, C-ip): pmf(i) for i < ip}; then add 1 - cdf(ip-1) to (0, C-ip).",
},
})
