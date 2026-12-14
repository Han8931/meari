TOPICS = []

# ---------------------------------------------------------------- 2.3 interface
TOPICS.append({
"title": "2.3 Distributions as an Interface",
"lesson": r"""
# Distributions as an Interface

> Book §2.1–2.3.3 (pp. 35–44).

The book builds its whole RL framework from scratch, and the first abstraction
it defines is the one everything else rests on: a **probability distribution**.
This lesson is about *why* it is designed the way it is.

## What is an abstraction?

A "compound idea" — one concept that stands for several. We build them in two
directions:

* **compose** parts into a unit (an engine is thousands of parts, but one idea);
* **unify** different things by what they share (many breeds, one "dog").

Working memory is small; abstractions are how code stays understandable.

## Implicit randomness is not enough

```python
from random import randint
def six_sided():
    return randint(1, 6)
```

This *samples* a die, but the distribution itself is invisible. You cannot ask
for its expectation, print it meaningfully, compare two of them, or tell this
function apart from any other that returns an int.

## Sampling is the least common denominator

Some distributions are fully known (Poisson with λ = 5: exact PMF, CDF,
expectation). Others come from complicated simulations where **all we can do
is draw samples**. An interface that demands more than sampling would exclude
those — so the base interface requires exactly one thing:

```python
from abc import ABC, abstractmethod

class Distribution(ABC):
    @abstractmethod
    def sample(self):
        ...
```

* `ABC` + `@abstractmethod` make it impossible to instantiate `Distribution`
  directly (`TypeError`) — it is an **interface**, a contract.
* Code that *requires* the interface (e.g. a simulator) and code that
  *provides* it (e.g. a die) can be written independently and still fit.

## Methods for free: `sample_n`

A non-abstract method on the abstract class works for every subclass:

```python
    def sample_n(self, n):
        return [self.sample() for _ in range(n)]
```

You get two benefits at once: every new distribution gets `sample_n` for free,
**and** a distribution with a faster bulk sampler (numpy) can override it.

## A concrete distribution with `@dataclass(frozen=True)`

```python
@dataclass(frozen=True)
class Die(Distribution):
    sides: int
    def sample(self) -> int:
        return random.randint(1, self.sides)
```

What `@dataclass` gives you (and the bugs it prevents):

| Hand-written | With dataclass |
|---|---|
| `__init__` that copies fields | generated |
| `__repr__` → `Die(sides=6)` (default is `<Die object at 0x…>`) | generated |
| `__eq__` comparing fields — easy to forget a field, or crash on `Die(6) == None` | generated, returns `False` for other types |

And `frozen=True` adds **immutability**:

* assigning `d.sides = 10` raises `dataclasses.FrozenInstanceError`;
* to "change" an object you create a modified copy: `dataclasses.replace(d, sides=20)`;
* frozen dataclasses get a `__hash__`, so they work as **dict keys and set
  members** — essential later, when *states* are dataclasses used as keys of
  transition maps and value functions.

Shared mutable objects create invisible connections between distant parts of a
program; immutable values behave like plain data (ints, strings). The book's
rule: **use frozen dataclasses unless there is a specific reason not to.**

## Type annotations

`sides: int` documents intent; external checkers (mypy, pyright) catch
`Die("foo")` *before* running. Python stays dynamically typed at runtime
("gradual typing"). In mathematical code, types should mirror the sets in the
maths: a function `V : 𝒩 → ℝ` should look like `Mapping[NonTerminal[S], float]`.

## Testing randomness

Random code is tested with (a) **seeded** generators for reproducibility and
(b) **statistical** checks with tolerances — e.g. the mean of 20 000 die rolls
is within 0.05 of 3.5. You will see both in this exercise.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Build the first layer of the framework.

1. `Distribution` — an abstract base class with abstract method `sample()` and a concrete method
   `sample_n(n)` returning a list of `n` samples. Instantiating `Distribution()` must raise `TypeError`.
2. `Die(sides)` — a **frozen dataclass** subclass; `sample()` returns a uniform int in `1..sides`.
   In `__post_init__`, raise `ValueError` unless `sides` is an `int` ≥ 1.
3. `Bernoulli(p)` — frozen dataclass; `sample()` returns `True` with probability `p` (use `random.random()`),
   else `False`. Raise `ValueError` unless `0 <= p <= 1`.
4. `Constant(value)` — frozen dataclass; `sample()` always returns `value`.

All randomness must go through the `random` module's global functions so `random.seed` makes runs reproducible.
""",
"starter": """
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, List

class Distribution(ABC):
    # TODO: abstract sample(), concrete sample_n(n)
    pass

@dataclass(frozen=True)
class Die(Distribution):
    sides: int

@dataclass(frozen=True)
class Bernoulli(Distribution):
    p: float

@dataclass(frozen=True)
class Constant(Distribution):
    value: Any
""",
"answer": """
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, List

class Distribution(ABC):
    @abstractmethod
    def sample(self):
        ...

    def sample_n(self, n: int) -> List:
        return [self.sample() for _ in range(n)]

@dataclass(frozen=True)
class Die(Distribution):
    sides: int

    def __post_init__(self):
        if not isinstance(self.sides, int) or isinstance(self.sides, bool) or self.sides < 1:
            raise ValueError(f"sides must be a positive int, got {self.sides!r}")

    def sample(self) -> int:
        return random.randint(1, self.sides)

@dataclass(frozen=True)
class Bernoulli(Distribution):
    p: float

    def __post_init__(self):
        if not 0.0 <= self.p <= 1.0:
            raise ValueError(f"p must be in [0, 1], got {self.p}")

    def sample(self) -> bool:
        return random.random() < self.p

@dataclass(frozen=True)
class Constant(Distribution):
    value: Any

    def sample(self):
        return self.value
""",
"tests": [
"""
try:
    Distribution()
except TypeError:
    pass
else:
    raise AssertionError("Distribution must be abstract")
""",
"""
import dataclasses
d = Die(6)
assert repr(d) == "Die(sides=6)", repr(d)
assert Die(6) == Die(6) and Die(6) != Die(8) and (Die(6) == None) is False
assert {Die(6): "abc"}[Die(6)] == "abc"           # hashable -> usable as a dict key
try:
    d.sides = 10
except dataclasses.FrozenInstanceError:
    pass
else:
    raise AssertionError("Die must be frozen")
assert dataclasses.replace(d, sides=20) == Die(20) and d == Die(6)
for bad in (0, -3, "foo", 2.5):
    try:
        Die(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(f"Die({bad!r}) should raise ValueError")
""",
"""
import random
random.seed(1)
xs = Die(6).sample_n(20000)
assert len(xs) == 20000 and set(xs) == {1, 2, 3, 4, 5, 6}
assert abs(sum(xs) / len(xs) - 3.5) < 0.05
random.seed(42); a = Die(20).sample_n(10)
random.seed(42); b = Die(20).sample_n(10)
assert a == b, "runs must be reproducible with random.seed"
""",
"""
import random
random.seed(3)
bs = Bernoulli(0.3).sample_n(20000)
assert all(isinstance(b, bool) for b in bs)
assert abs(sum(bs) / len(bs) - 0.3) < 0.02
assert Bernoulli(0.0).sample_n(50) == [False] * 50 and Bernoulli(1.0).sample_n(50) == [True] * 50
for bad in (-0.1, 1.1):
    try:
        Bernoulli(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Bernoulli p out of range must raise")
assert Constant("x").sample_n(3) == ["x", "x", "x"]
assert isinstance(Constant(1), Distribution) and isinstance(Die(2), Distribution)
""",
],
"hint": "@abstractmethod on sample makes the class abstract; validation goes in __post_init__, which dataclasses call after __init__.",
},
})

# ---------------------------------------------------------------- 2.3.4 generics / categorical
TOPICS.append({
"title": "2.3 Generic Types and a Categorical Distribution",
"lesson": r"""
# Generic Types and a Categorical Distribution

> Book §2.3.4–2.3.5 (pp. 45–48), and the `Categorical` class used from Chapter 3 on.

## Type variables

What does `Distribution.sample` return? A die gives `int`, a coin gives `str`,
a Gaussian gives `float`, a Markov process gives *states*. The interface must
cover all of them, so we make it **generic** in a type variable:

```python
from typing import Generic, TypeVar
A = TypeVar("A")

class Distribution(ABC, Generic[A]):
    @abstractmethod
    def sample(self) -> A: ...
```

Now `Die` is a `Distribution[int]`, a weather model is a `Distribution[str]`,
and a function can demand exactly what it needs:

```python
def expected_value(d: Distribution[float], n: int = 100) -> float:
    return statistics.mean(d.sample() for _ in range(n))
```

`expected_value(Die(6))` type-checks (an `int` is acceptable where a `float`
is expected); `expected_value(RandomName())` is flagged in the editor before
anything runs.

## When is an abstraction worth it?

Every abstraction adds a concept to learn. Ask: *what does it unify, what
mistakes does it prevent, what functionality does it enable?* For dice alone,
`Distribution` would be overkill. For RL — many domain-specific distributions,
and algorithms that must work for all of them — it pays for itself.

## Finite distributions: `Categorical`

Most of Chapter 3 needs distributions with finitely many outcomes and known
probabilities — next-state distributions of finite Markov processes, for
example the book's weather chain:

```python
Categorical({"Rain": 0.3, "Nice": 0.7})
```

Because the probabilities are *known*, a finite distribution can do much more
than sample:

| Method | Meaning |
|---|---|
| `probability(x)` | `P[X = x]` (0 for unseen outcomes) |
| `expectation(f)` | **exact** `E[f(X)] = Σ_x P[X=x]·f(x)` — no sampling noise |
| `map(f)` | the distribution of `f(X)`; outcomes that collide **add** their probabilities |
| iteration | `for x, p in dist` — the book iterates finite distributions this way |

### Sampling by inverse CDF

Order the outcomes `x_1, …, x_k` with probabilities `p_1, …, p_k`. Draw
`u ~ Uniform[0, 1)` and return the first `x_i` whose cumulative probability
`p_1 + … + p_i` exceeds `u`. Each outcome then owns an interval of length
`p_i` in `[0, 1)`, so it is returned with exactly probability `p_i`.

### Normalisation

The book's `Categorical` normalises its input so probabilities sum to 1 — a
convenience when weights come from counts. It also drops zero-probability
outcomes, which keeps transition maps sparse.

### `map` and why collisions add

If `X` is a die and `f(x) = x % 2`, then `f(X)` has two outcomes and
`P[f(X)=1] = P[X=1] + P[X=3] + P[X=5] = 1/2`. Mapping is how we will derive,
for instance, the *price* distribution from a *state* distribution.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement a generic finite distribution.

`Categorical(Generic[A])` is constructed from a mapping `{outcome: weight}`:
* weights must be ≥ 0 (else `ValueError`) and sum to > 0 (else `ValueError`);
* store **normalised** probabilities; drop outcomes whose weight is 0; keep insertion order.

Methods:
* `probability(x)` → probability of `x` (0.0 if absent).
* `outcomes()` → list of outcomes in insertion order.
* `__iter__` → yields `(outcome, probability)` pairs.
* `expectation(f)` → exact `Σ p·f(x)`.
* `map(f)` → new `Categorical` of `f(x)`, summing probabilities of colliding images.
* `sample()` → inverse-CDF sampling using one `random.random()` call.
* `sample_n(n)` → list of `n` samples.
* `__eq__` → equal when the supports match and every probability agrees within `1e-9`.
* `__repr__` → `Categorical({...})` showing the probabilities.
""",
"starter": """
import random
from typing import Callable, Dict, Generic, Iterator, List, Mapping, Tuple, TypeVar

A = TypeVar("A")
B = TypeVar("B")

class Categorical(Generic[A]):
    def __init__(self, weights: Mapping[A, float]):
        raise NotImplementedError
""",
"answer": """
import random
from typing import Callable, Dict, Generic, Iterator, List, Mapping, Tuple, TypeVar

A = TypeVar("A")
B = TypeVar("B")

class Categorical(Generic[A]):
    def __init__(self, weights: Mapping[A, float]):
        if any(w < 0 for w in weights.values()):
            raise ValueError("weights must be non-negative")
        total = sum(weights.values())
        if total <= 0:
            raise ValueError("weights must sum to a positive number")
        self._p: Dict[A, float] = {x: w / total for x, w in weights.items() if w > 0}

    def probability(self, x: A) -> float:
        return self._p.get(x, 0.0)

    def outcomes(self) -> List[A]:
        return list(self._p)

    def __iter__(self) -> Iterator[Tuple[A, float]]:
        return iter(self._p.items())

    def expectation(self, f: Callable[[A], float]) -> float:
        return sum(p * f(x) for x, p in self._p.items())

    def map(self, f: Callable[[A], B]) -> "Categorical[B]":
        out: Dict[B, float] = {}
        for x, p in self._p.items():
            y = f(x)
            out[y] = out.get(y, 0.0) + p
        return Categorical(out)

    def sample(self) -> A:
        u = random.random()
        acc = 0.0
        last = None
        for x, p in self._p.items():
            acc += p
            last = x
            if u < acc:
                return x
        return last  # guard against floating-point round-off

    def sample_n(self, n: int) -> List[A]:
        return [self.sample() for _ in range(n)]

    def __eq__(self, other) -> bool:
        if not isinstance(other, Categorical):
            return False
        if set(self._p) != set(other._p):
            return False
        return all(abs(p - other._p[x]) < 1e-9 for x, p in self._p.items())

    def __repr__(self) -> str:
        return f"Categorical({self._p!r})"
""",
"tests": [
"""
c = Categorical({"Rain": 3, "Nice": 7, "Snow": 0})
assert c.outcomes() == ["Rain", "Nice"]                 # zero weight dropped, order kept
assert abs(c.probability("Rain") - 0.3) < 1e-12 and c.probability("Snow") == 0.0
assert abs(sum(p for _, p in c) - 1.0) < 1e-12
assert repr(c).startswith("Categorical(")
for bad in ({"a": -1, "b": 2}, {"a": 0}, {}):
    try:
        Categorical(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(f"{bad} should raise ValueError")
""",
"""
die = Categorical({i: 1 for i in range(1, 7)})
assert abs(die.expectation(lambda x: x) - 3.5) < 1e-12
assert abs(die.expectation(lambda x: x * x) - 91 / 6) < 1e-12
parity = die.map(lambda x: x % 2)
assert parity == Categorical({0: 0.5, 1: 0.5}), parity
two = Categorical({(a, b): 1 for a in range(1, 7) for b in range(1, 7)}).map(lambda t: t[0] + t[1])
assert abs(two.probability(7) - 6 / 36) < 1e-12 and abs(two.probability(2) - 1 / 36) < 1e-12
assert Categorical({"x": 1, "y": 1}) != Categorical({"x": 1, "y": 2}) and (Categorical({"x": 1}) == 5) is False
""",
"""
import random
random.seed(0)
w = Categorical({"Rain": 0.3, "Nice": 0.7})
xs = w.sample_n(20000)
assert abs(xs.count("Rain") / 20000 - 0.3) < 0.015
random.seed(5); a = w.sample_n(30)
random.seed(5); b = w.sample_n(30)
assert a == b
# inverse CDF: one random() per sample, mapping [0,0.3) -> Rain, [0.3,1) -> Nice
class Fixed:
    def __init__(self, us): self.us = list(us)
    def __call__(self): return self.us.pop(0)
orig = random.random
random.random = Fixed([0.0, 0.29, 0.31, 0.999])
try:
    assert [w.sample() for _ in range(4)] == ["Rain", "Rain", "Nice", "Nice"]
finally:
    random.random = orig
""",
],
"hint": "Keep a dict of normalised probabilities; map() accumulates into a new dict with out[y] = out.get(y, 0) + p.",
},
})

# ---------------------------------------------------------------- 2.4.1 first-class functions
TOPICS.append({
"title": "2.4 First-Class Functions and Sampled Distributions",
"lesson": r"""
# First-Class Functions and Sampled Distributions

> Book §2.4–2.4.1 (pp. 48–51), and `SampledDistribution`, used in §3.8–3.9.

## Nouns and verbs

Classes model the *things* of a domain (nouns); methods are the actions on them
(verbs). But a method only exists attached to an object — you cannot pass
"sampling" or "the payoff computation" around on its own. In Python, functions
are **first-class values**: you can store them, pass them as arguments and
return them. This lets us abstract over **computation** itself.

```python
def repeat(action: Callable[[], None], n: int) -> None:
    for _ in range(n):
        action()
```

`Callable[[int, str], bool]` is the type of a function taking an `int` and a
`str` and returning a `bool`.

## Generalising `expected_value`

`expected_value(d: Distribution[float])` only works for numeric outcomes. To
get the expected payoff of a coin flip we pass the **mapping from outcomes to
numbers** as a function:

```python
def expected_value(d: Distribution[A], f: Callable[[A], float], n: int) -> float:
    return statistics.mean(f(d.sample()) for _ in range(n))

expected_value(coin, lambda c: 1.0 if c == "heads" else 0.0, 10_000)
```

## Lambdas

`lambda x: expr` is a function *literal* — like writing `3.0` instead of naming
a number. Use lambdas for short single expressions; use `def` for anything
needing statements or a meaningful name.

## A distribution defined by a function: `SampledDistribution`

Recall that sampling is the least common denominator. The most general
distribution is therefore *"whatever this function returns when called"*:

```python
@dataclass(frozen=True)
class SampledDistribution(Distribution[A]):
    sampler: Callable[[], A]
    expectation_samples: int = 10_000

    def sample(self) -> A:
        return self.sampler()
```

This is exactly how the book represents the inventory Markov Reward Process in
§3.9: the next `(state, reward)` pair comes from a function that draws a
Poisson demand and applies the business rules. No probabilities are ever
written down — the function *is* the distribution.

Since the distribution is only known through samples, its expectation can only
be **estimated**: average `f` over `expectation_samples` draws.

## Building distributions out of distributions

First-class functions let us transform distributions **lazily**, without
sampling anything up front:

* `d.map(f)` — the distribution of `f(X)`: a new `SampledDistribution` whose
  sampler is `lambda: f(d.sample())`.
* `d.apply(f)` — *dependent* composition: `f` takes an outcome and returns a
  **distribution**; sample `x` from `d`, then sample from `f(x)`. This is how
  a Markov process works: the next state's distribution depends on the current
  state. (Monad fans: `apply` is `bind`.)

A classic trap with closures: a lambda captures *variables*, not values. In a
loop, `lambda: f(x)` sees the **last** `x` unless you bind it, e.g.
`lambda x=x: f(x)` — the book does exactly this in `transition_reward`
(`def sample_next_state_reward(state=state)`).
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement distributions defined by functions.

1. `SampledDistribution(sampler, expectation_samples=10000)` — a frozen dataclass.
   * `sample()` calls `sampler()`.
   * `sample_n(n)` returns a list.
   * `expectation(f)` returns the mean of `f(sample())` over `expectation_samples` draws.
   * `map(f)` returns a new `SampledDistribution` of `f(X)` — **lazily**: calling `map` must not sample.
   * `apply(f)` where `f(x)` returns a distribution: a new `SampledDistribution` that samples `x`, then samples `f(x)`.
     It must also be lazy.
2. `expected_value(d, f, n)` — the Monte-Carlo mean of `f` over `n` samples of any object with `.sample()`.
3. `make_counters(k)` — return a list of `k` zero-argument functions where the i-th returns `i * i`.
   This is the closure late-binding trap: each function must remember its own `i`.

Use the `random` module for randomness in your own tests. The tests seed it.
""",
"starter": """
import random, statistics
from dataclasses import dataclass
from typing import Callable, Generic, List, TypeVar

A = TypeVar("A")
B = TypeVar("B")

@dataclass(frozen=True)
class SampledDistribution(Generic[A]):
    sampler: Callable[[], A]
    expectation_samples: int = 10000

def expected_value(d, f, n):
    raise NotImplementedError

def make_counters(k):
    return [lambda: i * i for i in range(k)]   # buggy on purpose — fix it
""",
"answer": """
import random, statistics
from dataclasses import dataclass
from typing import Callable, Generic, List, TypeVar

A = TypeVar("A")
B = TypeVar("B")

@dataclass(frozen=True)
class SampledDistribution(Generic[A]):
    sampler: Callable[[], A]
    expectation_samples: int = 10000

    def sample(self) -> A:
        return self.sampler()

    def sample_n(self, n: int) -> List[A]:
        return [self.sample() for _ in range(n)]

    def expectation(self, f: Callable[[A], float]) -> float:
        return statistics.mean(f(self.sample()) for _ in range(self.expectation_samples))

    def map(self, f: Callable[[A], B]) -> "SampledDistribution[B]":
        return SampledDistribution(lambda: f(self.sample()), self.expectation_samples)

    def apply(self, f) -> "SampledDistribution":
        return SampledDistribution(lambda: f(self.sample()).sample(), self.expectation_samples)

def expected_value(d, f, n):
    return statistics.mean(f(d.sample()) for _ in range(n))

def make_counters(k):
    return [lambda i=i: i * i for i in range(k)]
""",
"tests": [
"""
import random
random.seed(11)
die = SampledDistribution(lambda: random.randint(1, 6))
assert all(1 <= x <= 6 for x in die.sample_n(200))
assert abs(die.expectation(lambda x: x) - 3.5) < 0.08
coin = SampledDistribution(lambda: random.choice(["heads", "tails"]))
assert abs(expected_value(coin, lambda c: 1.0 if c == "heads" else 0.0, 20000) - 0.5) < 0.02
""",
"""
import random
calls = []
def sampler():
    calls.append(1)
    return random.randint(1, 6)
d = SampledDistribution(sampler)
sq = d.map(lambda x: x * x)
assert calls == [], "map must be lazy (no sampling when building)"
random.seed(2)
vals = sq.sample_n(500)
assert set(vals) <= {1, 4, 9, 16, 25, 36} and len(calls) == 500
""",
"""
import random
random.seed(4)
# apply: pick a die size, then roll that die -> a mixture distribution
sizes = SampledDistribution(lambda: random.choice([4, 8]))
mix = sizes.apply(lambda n: SampledDistribution(lambda: random.randint(1, n)))
xs = mix.sample_n(40000)
assert max(xs) <= 8 and min(xs) >= 1
# E = 0.5*2.5 + 0.5*4.5 = 3.5 ; P[x>4] = 0.5*0.5 = 0.25
assert abs(sum(xs) / len(xs) - 3.5) < 0.05
assert abs(sum(x > 4 for x in xs) / len(xs) - 0.25) < 0.01
""",
"""
fs = make_counters(5)
assert [f() for f in fs] == [0, 1, 4, 9, 16]
""",
],
"hint": "map returns SampledDistribution(lambda: f(self.sample())). For the counters, bind i as a default argument: lambda i=i: i*i.",
},
})

# ---------------------------------------------------------------- 2.4.2 iterators
TOPICS.append({
"title": "2.4 Iterators, Generators and Convergence",
"lesson": r"""
# Iterators, Generators and Convergence

> Book §2.4.2 (pp. 51–54). This pattern is reused by every iterative algorithm
> in the book (value iteration, policy iteration, TD learning…).

## The problem: who decides when to stop?

Newton's method for `√a` improves a guess `x` with `x ← (x + a/x)/2`:

```python
def sqrt(a, threshold):
    x, x_n = a / 2, a
    while abs(x_n - x) > threshold:
        x = x_n
        x_n = (x + a / x) / 2
    return x_n
```

The *stopping rule* is baked into the algorithm. But only the **caller** knows
how precise the answer must be, whether to cap iterations, or whether to log
intermediate values. Adding a parameter for each wish explodes the signature,
and every other iterative algorithm would duplicate the same logic.

The fix is to separate **producing** iterates from **consuming** them.

## Iterators consume, generators produce

Every `for` loop runs on an **iterator**. Lists, sets, `range`, `dict` (keys),
`.values()`, `.items()` all provide one. Iterators are first-class: pass them
to functions (`list(...)`, `itertools.takewhile(...)`).

A **generator** is a function with `yield`. Each `yield` hands one value to
the consumer and *pauses* the function until the next value is requested — so
an infinite loop is fine:

```python
def sqrt(a: float) -> Iterator[float]:
    x = a / 2
    while True:
        x = (x + a / x) / 2
        yield x
```

The caller now chooses: `itertools.islice(sqrt(25), 10)` for ten steps, or a
convergence rule.

## A general convergence operator

```python
def converge(values: Iterator[float], threshold: float) -> Iterator[float]:
    for a, b in itertools.pairwise(values):     # Python 3.10+
        yield a
        if abs(a - b) < threshold:
            break
```

(In the book's code base the final version also yields `b`, so the last value
is the converged one — that is what you will implement.)

## Iterator → iterator operations compose

Because `sqrt`, `converge` and `islice` each take and/or return iterators, you
can stack them:

```python
capped = itertools.islice(converge(sqrt(n), 1e-3), 10_000)
```

Each piece is written and tested once. This is exactly how the book later
writes value iteration: a generator `iterate(update, start)` yields successive
value functions `V_0, V_1, V_2, …`, and a separate `converged(...)` decides
when the change is small enough (using a *distance between value functions*,
not between floats).

## Generalising

* `iterate(step, start)` — yields `start, step(start), step(step(start)), …`
* `converge(values, done)` — generalise the threshold test to a predicate
  `done(prev, next)` so it works for dicts, vectors, anything.
* `converged(values, done)` — consume to the end, return the final value.
* `last(values)` — the final element of a finite iterator.

These four functions are the entire control-flow toolkit you need for dynamic
programming in Chapter 5.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Build the iteration toolkit used by every iterative algorithm in the book.

1. `iterate(step, start)` — an infinite generator: `start, step(start), step(step(start)), …`
2. `sqrt_iterates(a)` — Newton iterates for √a. Use `iterate`, starting from `a / 2` (the first yielded value is `a / 2`).
3. `converge(values, done)` — yield values from the iterator until `done(prev, next)` is true for two
   consecutive values. Yield `next` too, then stop. If the iterator ends first, just stop.
4. `converged(values, done)` — the last value that `converge` yields. Raise `ValueError` on an empty iterator.
5. `last(values)` — the final element of a finite iterator, or `None` if it is empty.
6. `close_enough(tol)` — returns a `done` predicate for floats: `abs(a - b) < tol`.
7. `dict_close_enough(tol)` — a predicate for dicts with the same keys: max over keys of `abs(a[k] - b[k]) < tol`.

No `while` loop is allowed in `converge`/`converged`: use iteration (`for`, `itertools`).
""",
"starter": """
import itertools
from typing import Callable, Iterator, Optional, TypeVar

X = TypeVar("X")

def iterate(step: Callable[[X], X], start: X) -> Iterator[X]:
    raise NotImplementedError

def sqrt_iterates(a: float) -> Iterator[float]:
    raise NotImplementedError

def converge(values: Iterator[X], done: Callable[[X, X], bool]) -> Iterator[X]:
    raise NotImplementedError

def converged(values: Iterator[X], done: Callable[[X, X], bool]) -> X:
    raise NotImplementedError

def last(values: Iterator[X]) -> Optional[X]:
    raise NotImplementedError

def close_enough(tol: float):
    raise NotImplementedError

def dict_close_enough(tol: float):
    raise NotImplementedError
""",
"answer": """
import itertools
from typing import Callable, Iterator, Optional, TypeVar

X = TypeVar("X")

def iterate(step: Callable[[X], X], start: X) -> Iterator[X]:
    state = start
    while True:
        yield state
        state = step(state)

def sqrt_iterates(a: float) -> Iterator[float]:
    return iterate(lambda x: (x + a / x) / 2, a / 2)

def converge(values: Iterator[X], done: Callable[[X, X], bool]) -> Iterator[X]:
    values = iter(values)
    a = next(values, None)
    if a is None:
        return
    yield a
    for b in values:
        yield b
        if done(a, b):
            return
        a = b

def last(values: Iterator[X]) -> Optional[X]:
    result = None
    for result in values:
        pass
    return result

def converged(values: Iterator[X], done: Callable[[X, X], bool]) -> X:
    sentinel = object()
    result = sentinel
    for result in converge(values, done):
        pass
    if result is sentinel:
        raise ValueError("converged() of an empty iterator")
    return result

def close_enough(tol: float):
    return lambda a, b: abs(a - b) < tol

def dict_close_enough(tol: float):
    return lambda a, b: max(abs(a[k] - b[k]) for k in a) < tol
""",
"tests": [
"""
import itertools
assert list(itertools.islice(iterate(lambda x: x * 2, 1), 5)) == [1, 2, 4, 8, 16]
first = list(itertools.islice(sqrt_iterates(25), 3))
assert first[0] == 12.5 and abs(first[1] - 7.25) < 1e-12
""",
"""
import math
r = converged(sqrt_iterates(2.0), close_enough(1e-12))
assert abs(r - math.sqrt(2)) < 1e-12
seq = list(converge(iter([1.0, 0.5, 0.4, 0.399, 0.3]), close_enough(0.01)))
assert seq == [1.0, 0.5, 0.4, 0.399], seq        # stops after the close pair, keeps the last value
assert list(converge(iter([]), close_enough(1))) == []
assert list(converge(iter([1, 5, 9]), close_enough(0.5))) == [1, 5, 9]   # iterator ran out
try:
    converged(iter([]), close_enough(1))
except ValueError:
    pass
else:
    raise AssertionError("converged of empty iterator must raise")
""",
"""
import itertools, math
# fixed point of cos: x = cos(x) ≈ 0.7390851332
fp = converged(iterate(math.cos, 1.0), close_enough(1e-12))
assert abs(fp - 0.7390851332151607) < 1e-9
# composition with islice caps a run that would never converge
capped = list(itertools.islice(converge(iterate(lambda x: x + 1, 0), close_enough(0.5)), 100))
assert len(capped) == 100
assert last(iter([1, 2, 3])) == 3 and last(iter([])) is None
""",
"""
# dict-valued iteration: a tiny Bellman-style update converges to V = 1/(1-0.5) = 2 in both states
step = lambda V: {"a": 1 + 0.5 * V["b"], "b": 1 + 0.5 * V["a"]}
V = converged(iterate(step, {"a": 0.0, "b": 0.0}), dict_close_enough(1e-10))
assert abs(V["a"] - 2) < 1e-9 and abs(V["b"] - 2) < 1e-9
""",
],
"hint": "In converge, keep the previous value a; for each new b: yield b, stop if done(a, b), else a = b.",
},
})
