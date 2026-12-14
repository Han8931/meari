"""Extra hands-on chapter-1 topics: RL intuition through code."""

# ---------------------------------------------------------------- loop
LOOP = {
"title": "1.5 Practice - The Agent-Environment Loop in Code",
"lesson": r"""
# Practice: The Agent–Environment Loop in Code

> Builds on §1.5. No new theory — this lesson makes the loop *tangible*.

## The whole of RL fits in eight lines

Every RL system, from a toy to AlphaGo, runs this loop:

```python
state = env.reset()
done = False
while not done:
    action = policy(state)                     # agent decides
    state, reward, done = env.step(action)     # world responds
    rewards.append(reward)                     # we remember what happened
```

Everything else in the book is about **what goes inside `policy`** and **how
to improve it using the `rewards` we collect.**

### Analogy: a shopkeeper's day

Each evening a shopkeeper (agent) looks at the shelves (state) and decides how
many bikes to order (action). Overnight and during the next day, customers show
up at random (environment), bikes are sold or customers are turned away, and
the day's profit is recorded (reward). Tomorrow evening there is a new shelf
count (next state). Repeat for a year: that's one long *episode*. This exact
story becomes the book's **inventory example** in Chapter 3.

## The environment interface

We give environments a tiny, standard interface (popularised by OpenAI Gym):

| Method | Returns | Meaning |
|---|---|---|
| `reset()` | first state | start a new episode |
| `step(action)` | `(next_state, reward, done)` | advance one time step |

The environment owns the randomness; for reproducible experiments it carries
its own `random.Random(seed)` generator instead of the global one.

## Trajectories

One run of the loop produces a **trajectory** (also *episode* or *trace*):

```text
S_0, A_0, R_1, S_1, A_1, R_2, S_2, …, S_T
```

Store it as a list of `(state, action, reward, next_state)` steps. From the
rewards you compute the return `G_0` (previous lesson); averaging `G_0` over
many episodes estimates *how good the policy is* — the first, simplest form of
**policy evaluation by simulation** (Monte-Carlo, Chapter 11).

## The exercise environment: a coin-flip savings game

* State: your current wealth `w`, an integer.
* Actions: `"safe"` (gain 1 for sure) or `"bet"` (gain 3 with prob 0.5,
  lose 2 with prob 0.5).
* The episode ends after `horizon` steps or as soon as wealth drops to `≤ 0`
  (bankrupt).
* Reward = change in wealth on that step.

The bet has expected gain `0.5·3 − 0.5·2 = 0.5 < 1`, so "always safe" should
win on average — but you will *see* it in the numbers rather than take it on
faith. That is the habit the book wants: verify theory with small simulations.

There is a twist the simulation reveals: ten bets would earn `10 × 0.5 = 5` on
average *if you could never go broke*, but an early run of losses ends the game
(bankruptcy is an **absorbing**, terminal outcome). The measured average is
closer to 4.1. Termination changes values, a point Chapter 3 makes precise.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement an environment, an episode runner and a policy evaluator.

1. `SavingsGame(start_wealth=5, horizon=10, seed=0)`:
   * `reset()` sets wealth to `start_wealth` and the step counter to 0, and returns the wealth.
   * `step(action)` applies the action:
     * `"safe"` → `+1`.
     * `"bet"` → `+3` if `self.rng.random() < 0.5`, else `-2`.
     * Anything else raises `ValueError`.
     * It returns `(wealth, reward, done)`, where `done` is true when the step counter reaches `horizon` or wealth is `≤ 0`.
   * Use `self.rng = random.Random(seed)`, created in `__init__` (not in `reset`).
2. `run_episode(env, policy)` → list of `(state, action, reward, next_state)` tuples; `policy(state)` returns an action.
3. `episode_return(trajectory, gamma=1.0)` → discounted sum of the rewards.
4. `evaluate(env, policy, n_episodes, gamma=1.0)` → average return over `n_episodes` episodes.
5. Two policies: `always_safe(state)` and `bet_when_poor(state)`. The second bets when wealth < 5, else plays safe.
""",
"starter": """
import random
from typing import Callable, List, Tuple

class SavingsGame:
    def __init__(self, start_wealth: int = 5, horizon: int = 10, seed: int = 0):
        raise NotImplementedError

def run_episode(env, policy) -> List[Tuple]:
    raise NotImplementedError

def episode_return(trajectory, gamma: float = 1.0) -> float:
    raise NotImplementedError

def evaluate(env, policy, n_episodes: int, gamma: float = 1.0) -> float:
    raise NotImplementedError

def always_safe(state):
    raise NotImplementedError

def bet_when_poor(state):
    raise NotImplementedError
""",
"answer": """
import random
from typing import Callable, List, Tuple

class SavingsGame:
    def __init__(self, start_wealth: int = 5, horizon: int = 10, seed: int = 0):
        self.start_wealth = start_wealth
        self.horizon = horizon
        self.rng = random.Random(seed)
        self.wealth = start_wealth
        self.t = 0

    def reset(self) -> int:
        self.wealth, self.t = self.start_wealth, 0
        return self.wealth

    def step(self, action: str):
        if action == "safe":
            reward = 1
        elif action == "bet":
            reward = 3 if self.rng.random() < 0.5 else -2
        else:
            raise ValueError(f"unknown action {action!r}")
        self.wealth += reward
        self.t += 1
        done = self.t >= self.horizon or self.wealth <= 0
        return self.wealth, reward, done

def run_episode(env, policy) -> List[Tuple]:
    traj = []
    state, done = env.reset(), False
    while not done:
        action = policy(state)
        next_state, reward, done = env.step(action)
        traj.append((state, action, reward, next_state))
        state = next_state
    return traj

def episode_return(trajectory, gamma: float = 1.0) -> float:
    g = 0.0
    for _, _, r, _ in reversed(trajectory):
        g = r + gamma * g
    return g

def evaluate(env, policy, n_episodes: int, gamma: float = 1.0) -> float:
    return sum(episode_return(run_episode(env, policy), gamma) for _ in range(n_episodes)) / n_episodes

def always_safe(state):
    return "safe"

def bet_when_poor(state):
    return "bet" if state < 5 else "safe"
""",
"tests": [
"""
env = SavingsGame(start_wealth=5, horizon=4, seed=1)
traj = run_episode(env, always_safe)
assert traj == [(5, "safe", 1, 6), (6, "safe", 1, 7), (7, "safe", 1, 8), (8, "safe", 1, 9)], traj
assert episode_return(traj) == 4 and abs(episode_return(traj, 0.5) - 1.875) < 1e-12
""",
"""
env = SavingsGame(start_wealth=2, horizon=50, seed=3)
for _ in range(200):
    traj = run_episode(env, lambda s: "bet")
    # consecutive steps chain together and the episode ends on bankruptcy or the horizon
    for a, b in zip(traj, traj[1:]):
        assert a[3] == b[0]
    assert traj[-1][3] <= 0 or len(traj) == 50
    assert all(st > 0 for st, _, _, _ in traj)
try:
    env.step("yolo")
except ValueError:
    pass
else:
    raise AssertionError("unknown action must raise ValueError")
""",
"""
# reproducible: same seed -> same episodes
a = [episode_return(run_episode(SavingsGame(seed=9), lambda s: "bet")) for _ in range(1)]
b = [episode_return(run_episode(SavingsGame(seed=9), lambda s: "bet")) for _ in range(1)]
assert a == b
# the rng must persist across resets (not re-seeded every episode)
env = SavingsGame(seed=4, horizon=30, start_wealth=50)
eps = [tuple(run_episode(env, lambda s: "bet")) for _ in range(5)]
assert len(set(eps)) > 1, "every episode was identical: is reset() re-seeding the rng?"
""",
"""
env = SavingsGame(start_wealth=5, horizon=10, seed=0)
safe = evaluate(env, always_safe, 2000)
assert safe == 10.0, safe
risky = evaluate(env, lambda s: "bet", 4000)
# 10 bets * 0.5 = 5 if you could never go broke; ruin ends episodes early, so it is ≈ 4.1
assert risky < safe and 3.7 < risky < 4.5, risky
assert bet_when_poor(3) == "bet" and bet_when_poor(5) == "safe" and always_safe(0) == "safe"
""",
],
"hint": "run_episode: reset, then loop while not done: a = policy(s); s2, r, done = env.step(a); append (s, a, r, s2); s = s2.",
},
}

# ---------------------------------------------------------------- bandit
BANDIT = {
"title": "1.7 Practice - Explore or Exploit with Epsilon-Greedy",
"lesson": r"""
# Practice: Explore or Exploit with ε-Greedy

> Builds on §1.7 (exploration vs exploitation). Full treatment: Chapter 15.

## The simplest RL problem: a row of slot machines

A **multi-armed bandit** strips RL down to one difficulty — exploration. There
are `k` slot machines ("one-armed bandits"). Each pull of arm `a` pays a random
reward with unknown mean `μ_a`. There is **no state** and no delayed effect:
every round you just pick an arm. Goal: maximise total reward over many pulls.

### Analogy: choosing lunch

You know three restaurants. Restaurant A was great twice; B was mediocre once;
C you've never tried. Going to A every day is **exploiting** what you know.
Trying C is **exploring**: it may be a hidden gem, or a dud. If you never
explore you might miss something better forever; if you always explore you
waste lunches on bad places.

## Estimating each arm: the running average

Keep, for each arm, the number of pulls `N(a)` and the average reward `Q(a)`.
After observing reward `r` from arm `a`:

```text
N(a) ← N(a) + 1
Q(a) ← Q(a) + (r − Q(a)) / N(a)
```

This **incremental mean** equals the plain average without storing all
rewards. Read it as *"move the estimate toward the new observation by a step
of size 1/N"*. The shape `estimate ← estimate + step·(target − estimate)`
reappears in **every** RL algorithm (TD learning, Q-learning…). Learn it now.

## ε-greedy

With probability `ε` pick a uniformly random arm (explore); otherwise pick the
arm with the highest `Q` (exploit), breaking ties by the lowest index.

* `ε = 0`: pure greed. It can lock onto the first arm that looks decent.
* `ε = 1`: pure randomness, which never uses what it learned.
* Small `ε` (say 0.1): mostly exploit, keep checking the others.

## Measuring success: regret

**Regret** after `T` pulls = `T·μ* − Σ (rewards received)`, where `μ*` is the best
arm's mean. It is the price of not knowing the best arm in advance. Good
algorithms make regret grow slowly. Chapter 15 shows smarter strategies (UCB,
Thompson sampling) that beat ε-greedy.

## Why this matters for finance

Choosing among strategies, brokers, or ad placements with unknown payoffs is a
bandit problem. In full RL, exploration is harder still: an exploratory action
also changes *which states you see next*.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Implement an ε-greedy bandit agent.

1. `BanditEnv(means, seed)` — `pull(a)` returns a Gaussian reward `rng.gauss(means[a], 1.0)`, using `self.rng = random.Random(seed)`.
2. `EpsilonGreedy(k, epsilon, seed)`:
   * `counts` (list of ints) and `values` (list of floats), all zero to start.
   * `select()`: with probability `epsilon` (test `self.rng.random() < epsilon`), return `self.rng.randrange(k)`.
     Otherwise return the index of the max `values`, lowest index on ties.
   * `update(a, r)`: incremental mean, `values[a] += (r - values[a]) / counts[a]`, after incrementing `counts[a]`.
3. `run_bandit(env, agent, steps)` → `(total_reward, choices)`, where `choices` is the list of arms pulled.
4. `regret(means, choices)` → `len(choices) * max(means) - sum(means[a] for a in choices)`
   (expected regret, which uses the true means and so has no noise).
""",
"starter": """
import random
from typing import List, Sequence, Tuple

class BanditEnv:
    def __init__(self, means: Sequence[float], seed: int = 0):
        raise NotImplementedError

class EpsilonGreedy:
    def __init__(self, k: int, epsilon: float, seed: int = 0):
        raise NotImplementedError

def run_bandit(env, agent, steps: int) -> Tuple[float, List[int]]:
    raise NotImplementedError

def regret(means, choices) -> float:
    raise NotImplementedError
""",
"answer": """
import random
from typing import List, Sequence, Tuple

class BanditEnv:
    def __init__(self, means: Sequence[float], seed: int = 0):
        self.means = list(means)
        self.rng = random.Random(seed)

    def pull(self, a: int) -> float:
        return self.rng.gauss(self.means[a], 1.0)

class EpsilonGreedy:
    def __init__(self, k: int, epsilon: float, seed: int = 0):
        self.k = k
        self.epsilon = epsilon
        self.rng = random.Random(seed)
        self.counts = [0] * k
        self.values = [0.0] * k

    def select(self) -> int:
        if self.rng.random() < self.epsilon:
            return self.rng.randrange(self.k)
        best = 0
        for a in range(1, self.k):
            if self.values[a] > self.values[best]:
                best = a
        return best

    def update(self, a: int, r: float) -> None:
        self.counts[a] += 1
        self.values[a] += (r - self.values[a]) / self.counts[a]

def run_bandit(env, agent, steps: int) -> Tuple[float, List[int]]:
    total, choices = 0.0, []
    for _ in range(steps):
        a = agent.select()
        r = env.pull(a)
        agent.update(a, r)
        total += r
        choices.append(a)
    return total, choices

def regret(means, choices) -> float:
    return len(choices) * max(means) - sum(means[a] for a in choices)
""",
"tests": [
"""
ag = EpsilonGreedy(3, 0.0)
for r in (1.0, 2.0, 6.0):
    ag.update(1, r)
assert ag.counts == [0, 3, 0] and abs(ag.values[1] - 3.0) < 1e-12     # incremental mean
assert ag.select() == 1
ag2 = EpsilonGreedy(4, 0.0)
assert ag2.select() == 0                                             # ties -> lowest index
""",
"""
assert regret([1.0, 2.0], [0, 1, 1, 0]) == 2.0
env = BanditEnv([0.0, 5.0], seed=1)
xs = [env.pull(1) for _ in range(5000)]
assert abs(sum(xs) / len(xs) - 5.0) < 0.06
""",
"""
means = [0.2, 0.5, 1.0, 0.1, 0.7]
def avg_regret(eps):
    total = 0.0
    for seed in range(20):
        _, ch = run_bandit(BanditEnv(means, seed), EpsilonGreedy(len(means), eps, seed + 100), 1000)
        total += regret(means, ch)
    return total / 20
greedy, explore, random_play = avg_regret(0.0), avg_regret(0.1), avg_regret(1.0)
# Some exploration beats both extremes on this problem
assert explore < greedy and explore < random_play, (greedy, explore, random_play)
""",
"""
means = [0.0, 1.0]
_, ch = run_bandit(BanditEnv(means, 7), EpsilonGreedy(2, 0.1, 8), 3000)
assert ch[-1000:].count(1) > 900     # it has learned the better arm
""",
],
"hint": "update: increment counts[a] first, then values[a] += (r - values[a]) / counts[a].",
},
}

# ---------------------------------------------------------------- gridworld
GRID = {
"title": "1.8 Practice - Gridworld and the Optimal Policy",
"lesson": r"""
# Practice: Gridworld and the Optimal Policy

> Builds on §1.8. A picture of what `V*` and `π*` look like.

## The world

A small grid. The agent moves `N`, `S`, `E`, `W`. Some cells are special:

```text
. . . G        G = goal   (+10, episode ends)
. # . P        P = pit    (−10, episode ends)
S . . .        # = wall   (cannot enter; bumping leaves you in place)
               every move costs −1
```

Moves are **slippery**: with probability `1 − slip` you go where you intended;
with probability `slip` you go in a random one of the two *perpendicular*
directions (split evenly). Slipping is the environment's uncertainty.

### Analogy: walking on ice past a hole

On a dry floor you'd take the shortest path to the door even if it brushes past
a hole in the ice. On a slippery floor you give the hole a wide berth, even if
that takes longer. **The optimal policy depends on the uncertainty**, not just
on the map. Value iteration discovers this automatically. Watch for it in the
exercise: with high slip, the policy near the pit steers away from it.

## Reading `V*` as a heat map

After value iteration, print `V*` on the grid. Values rise toward the goal like
a hill, and fall near the pit. The optimal policy is just *"walk uphill"*:
in each cell, choose the action whose expected `reward + γ·V*(next)` is
largest. This is the greedy policy from the previous lesson.

## How value iteration "spreads" information

Start with `V = 0` everywhere. After one backup, only cells **next to** the goal
or pit know about them. After two, cells two steps away know, and so on. Value
information spreads outward from the rewards, one step per iteration. This is
the GPS analogy in motion.

## Encoding the grid as an MDP

* States: `(row, col)` of every non-wall cell. Goal and pit cells are
  **terminal**: they are not keys of the transition table, so their value is 0
  and the episode stops there.
* Transitions: for each state and action, list `(prob, reward, next_state)`.
  The reward is `−1` per move, plus `+10` when you enter the goal or `−10` when
  you enter the pit.

You will reuse `value_iteration` and `greedy_policy` from the Bellman lesson.
They are re-provided below the starter, so this exercise is about **modelling**:
turning a problem description into an MDP. That is a core skill of the book.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Turn a grid description into an MDP and solve it.

`build_grid_mdp(grid, slip)` where `grid` is a list of strings using `.`, `#`, `S`, `G`, `P`. It returns
`p[state][action] = [(prob, reward, next_state), ...]` for every non-wall, non-terminal cell (`S` and `.` cells).
* Actions are `"N","S","E","W"`, as `(dr, dc)` = N(-1,0), S(1,0), E(0,1), W(0,-1).
* Intended direction with prob `1 - slip`. Each of the two perpendicular directions has prob `slip / 2`
  (N/S are perpendicular to E/W).
* Moving off the grid or into `#` leaves you in place.
* Reward is `-1` per move, plus `10` when landing on `G` and `-10` when landing on `P`.
* Merge outcomes that land on the same cell by adding their probabilities, so each next state appears once per action.

Also write `policy_grid(grid, policy)`. It returns the grid as a list of strings, with each solvable cell replaced
by an arrow `^ v > <` for `N S E W`. `#`, `G`, `P` stay as they are.

`value_iteration(p, gamma)` and `greedy_policy(V, p, gamma)` are provided.
""",
"starter": """
from typing import Dict, List, Tuple

MOVES = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
PERP = {"N": ("E", "W"), "S": ("E", "W"), "E": ("N", "S"), "W": ("N", "S")}

def build_grid_mdp(grid: List[str], slip: float):
    raise NotImplementedError

def policy_grid(grid: List[str], policy: Dict) -> List[str]:
    raise NotImplementedError

# ---- provided (from the Bellman lesson) ----
def _q(V, p, s, a, g):
    return sum(pr * (r + g * V.get(s2, 0.0)) for pr, r, s2 in p[s][a])

def value_iteration(p, gamma, tol=1e-10):
    V = {s: 0.0 for s in p}
    while True:
        V2 = {s: max(_q(V, p, s, a, gamma) for a in p[s]) for s in p}
        if max(abs(V2[s] - V[s]) for s in p) < tol:
            return V2
        V = V2

def greedy_policy(V, p, gamma):
    return {s: max(sorted(p[s]), key=lambda a: _q(V, p, s, a, gamma)) for s in p}
""",
"answer": """
from typing import Dict, List, Tuple

MOVES = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
PERP = {"N": ("E", "W"), "S": ("E", "W"), "E": ("N", "S"), "W": ("N", "S")}
ARROWS = {"N": "^", "S": "v", "E": ">", "W": "<"}

def _move(grid, cell, d):
    r, c = cell
    dr, dc = MOVES[d]
    nr, nc = r + dr, c + dc
    if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != "#":
        return (nr, nc)
    return cell

def build_grid_mdp(grid: List[str], slip: float):
    p = {}
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch not in ".S":
                continue
            p[(r, c)] = {}
            for a in MOVES:
                outcomes = [(1 - slip, a)] + [(slip / 2, d) for d in PERP[a]]
                merged: Dict[Tuple[int, int], float] = {}
                for prob, d in outcomes:
                    if prob == 0:
                        continue
                    nxt = _move(grid, (r, c), d)
                    merged[nxt] = merged.get(nxt, 0.0) + prob
                lst = []
                for nxt, prob in merged.items():
                    cell = grid[nxt[0]][nxt[1]]
                    reward = -1 + (10 if cell == "G" else -10 if cell == "P" else 0)
                    lst.append((prob, reward, nxt))
                p[(r, c)][a] = lst
    return p

def policy_grid(grid: List[str], policy: Dict) -> List[str]:
    out = []
    for r, row in enumerate(grid):
        out.append("".join(ARROWS[policy[(r, c)]] if (r, c) in policy else ch
                           for c, ch in enumerate(row)))
    return out

def _q(V, p, s, a, g):
    return sum(pr * (r + g * V.get(s2, 0.0)) for pr, r, s2 in p[s][a])

def value_iteration(p, gamma, tol=1e-10):
    V = {s: 0.0 for s in p}
    while True:
        V2 = {s: max(_q(V, p, s, a, gamma) for a in p[s]) for s in p}
        if max(abs(V2[s] - V[s]) for s in p) < tol:
            return V2
        V = V2

def greedy_policy(V, p, gamma):
    return {s: max(sorted(p[s]), key=lambda a: _q(V, p, s, a, gamma)) for s in p}
""",
"tests": [
"""
grid = ["...G",
        ".#.P",
        "S..."]
p = build_grid_mdp(grid, 0.0)
assert (1, 1) not in p and (0, 3) not in p and (1, 3) not in p     # wall and terminals excluded
assert len(p) == 9
assert p[(2, 0)]["W"] == [(1.0, -1, (2, 0))]                        # off-grid: stay
assert p[(0, 1)]["S"] == [(1.0, -1, (0, 1))]                        # into wall: stay
assert p[(0, 2)]["E"] == [(1.0, 9, (0, 3))]                         # enter goal: -1 + 10
assert p[(2, 3)]["N"] == [(1.0, -11, (1, 3))]                       # enter pit: -1 - 10
""",
"""
grid = ["...G",
        ".#.P",
        "S..."]
p = build_grid_mdp(grid, 0.2)
for s, acts in p.items():
    for a, outs in acts.items():
        assert abs(sum(pr for pr, _, _ in outs) - 1.0) < 1e-12
        assert len({nxt for _, _, nxt in outs}) == len(outs)       # merged
north = dict((nxt, pr) for pr, _, nxt in p[(2, 0)]["N"])
assert abs(north[(1, 0)] - 0.8) < 1e-12 and abs(north[(2, 0)] - 0.1) < 1e-12 and abs(north[(2, 1)] - 0.1) < 1e-12
""",
"""
grid = ["...G",
        ".#.P",
        "S..."]
p = build_grid_mdp(grid, 0.0)
V = value_iteration(p, 1.0)
assert abs(V[(0, 2)] - 9) < 1e-9 and abs(V[(2, 0)] - 5) < 1e-9, V   # 5 moves: 4 * -1 + 9
pg = policy_grid(grid, greedy_policy(V, p, 1.0))
assert pg[0][3] == "G" and pg[1][1] == "#" and pg[1][3] == "P"
assert pg[0][2] == ">" and pg[1][2] == "^", pg
""",
"""
# With heavy slip, the cell just below the goal (and next to the pit) avoids moving toward the pit.
grid = ["...G",
        ".#.P",
        "S..."]
pol = greedy_policy(value_iteration(build_grid_mdp(grid, 0.6), 0.95), build_grid_mdp(grid, 0.6), 0.95)
assert pol[(2, 3)] != "N"            # moving N from (2,3) walks straight into the pit
V_slip = value_iteration(build_grid_mdp(grid, 0.6), 0.95)
V_dry = value_iteration(build_grid_mdp(grid, 0.0), 0.95)
assert all(V_slip[s] <= V_dry[s] + 1e-9 for s in V_dry)  # uncertainty never helps here
""",
],
"hint": "For each (cell, action): outcomes = [(1-slip, a), (slip/2, perp1), (slip/2, perp2)]; move each, then merge into a dict keyed by next cell.",
},
}

# ---------------------------------------------------------------- planning vs learning
MC = {
"title": "1.8 Practice - Planning vs Learning, Side by Side",
"lesson": r"""
# Practice: Planning vs Learning, Side by Side

> Builds on §1.8. A preview of Chapter 11 (Monte-Carlo prediction).

## Two ways to know how good a policy is

Suppose someone hands you a policy `π` and asks: *what is `V^π(s)` for each
state?* There are two fundamentally different ways to answer.

**Planning (Dynamic Programming).** You have the rulebook: the transition
probabilities `p`. You compute `V^π` with Bellman backups. You never play the
game, you just reason about it. Exact, but you need `p`.

**Learning (Reinforcement Learning).** You don't have the rulebook, only the
ability to *play* (a simulator, or the real world). You play many episodes from
`s`, record the returns, and average them:

```text
V^π(s) ≈ (G^(1) + G^(2) + … + G^(n)) / n
```

This is **Monte-Carlo prediction**, the simplest RL algorithm. By the law of
large numbers it converges to the true `V^π(s)`, and its error shrinks like
`1/√n`. Four times the episodes buys only twice the accuracy.

### Analogy: estimating a commute

* *Planning*: you have the full traffic model (light timings, jam
  probabilities) and compute the expected commute on paper.
* *Learning*: you drive the route every day for a month and average the times.

Both converge to the same number. The driver needs no model, but pays in
experience, and their estimate is noisy.

## The incremental form

Instead of storing every return, update a running average after each episode:

```text
N(s) ← N(s) + 1
V(s) ← V(s) + (G − V(s)) / N(s)
```

The same "move toward the target" shape as the bandit lesson. In Chapter 11 the
step `1/N` becomes a constant learning rate `α`, and the target `G` becomes
`R + γ·V(s')`. That one change turns Monte-Carlo into **Temporal-Difference**
learning.

## Every-visit returns from one episode

A single episode `s_0, r_1, s_1, r_2, …` gives a return for **every** state it
passes through. Compute all of them in one backward pass (`G ← r + γG`, which
you know), then update each visited state. Using every visit is simpler; using
only the first visit in each episode is the other textbook option. Both
converge.

## The experiment in this exercise

A 5-state random walk, a classic RL test bed:

```text
[T0] ← A ⇄ B ⇄ C ⇄ D ⇄ E → [T6]
```

Each step moves left or right with probability ½. Exiting right pays **+1**, and
everything else pays 0 (γ = 1). The true values are `A..E = 1/6, 2/6, …, 5/6`.
You will compute them **both ways** and check that learning matches planning.
""",
"study": {
"kind": "code", "lang": "python",
"prompt": """
Compare planning and learning on the 5-state random walk.

States are the integers 1..5 (A..E). 0 and 6 are terminal. From s, move to s-1 or s+1 with prob 0.5.
The reward is 1 only on the transition into 6, else 0. Use gamma = 1.

1. `random_walk_mdp()` → transitions `p[s] = [(0.5, r, s-1), (0.5, r', s+1)]` for s in 1..5 (no actions: a Markov reward process).
2. `dp_values(p, gamma, sweeps)` → start from zeros and do `sweeps` synchronous backups,
   `V[s] = Σ prob * (r + gamma * V.get(s2, 0))`.
3. `sample_episode(start, rng)` → list of `(state, reward)` pairs, where `reward` is the reward received on leaving `state`,
   until termination. Use `rng.random() < 0.5` to move left.
4. `mc_values(n_episodes, seed, gamma=1.0)` → every-visit Monte-Carlo with incremental means.
   Each episode starts at 3 (state C). Use `rng = random.Random(seed)`.
   Return a dict for the states that were visited.
""",
"starter": """
import random
from typing import Dict, List, Tuple

def random_walk_mdp():
    raise NotImplementedError

def dp_values(p, gamma: float, sweeps: int) -> Dict[int, float]:
    raise NotImplementedError

def sample_episode(start: int, rng: random.Random) -> List[Tuple[int, float]]:
    raise NotImplementedError

def mc_values(n_episodes: int, seed: int, gamma: float = 1.0) -> Dict[int, float]:
    raise NotImplementedError
""",
"answer": """
import random
from typing import Dict, List, Tuple

def random_walk_mdp():
    return {s: [(0.5, 0.0, s - 1), (0.5, 1.0 if s + 1 == 6 else 0.0, s + 1)] for s in range(1, 6)}

def dp_values(p, gamma: float, sweeps: int) -> Dict[int, float]:
    V = {s: 0.0 for s in p}
    for _ in range(sweeps):
        V = {s: sum(pr * (r + gamma * V.get(s2, 0.0)) for pr, r, s2 in p[s]) for s in p}
    return V

def sample_episode(start: int, rng: random.Random) -> List[Tuple[int, float]]:
    s, out = start, []
    while 1 <= s <= 5:
        s2 = s - 1 if rng.random() < 0.5 else s + 1
        out.append((s, 1.0 if s2 == 6 else 0.0))
        s = s2
    return out

def mc_values(n_episodes: int, seed: int, gamma: float = 1.0) -> Dict[int, float]:
    rng = random.Random(seed)
    V: Dict[int, float] = {}
    N: Dict[int, int] = {}
    for _ in range(n_episodes):
        g = 0.0
        for s, r in reversed(sample_episode(3, rng)):
            g = r + gamma * g
            N[s] = N.get(s, 0) + 1
            V[s] = V.get(s, 0.0) + (g - V.get(s, 0.0)) / N[s]
    return V
""",
"tests": [
"""
p = random_walk_mdp()
assert sorted(p) == [1, 2, 3, 4, 5]
assert p[5] == [(0.5, 0.0, 4), (0.5, 1.0, 6)] and p[1] == [(0.5, 0.0, 0), (0.5, 0.0, 2)]
V1 = dp_values(p, 1.0, 1)
assert V1 == {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.5}     # after 1 sweep only E knows about the reward
""",
"""
V = dp_values(random_walk_mdp(), 1.0, 2000)
for s in range(1, 6):
    assert abs(V[s] - s / 6) < 1e-6, V
""",
"""
import random
ep = sample_episode(3, random.Random(1))
assert ep[0][0] == 3 and all(1 <= s <= 5 for s, _ in ep)
assert sum(r for _, r in ep) in (0.0, 1.0)
for (s, _), (s2, _) in zip(ep, ep[1:]):
    assert abs(s - s2) == 1
""",
"""
mc = mc_values(20000, seed=0)
truth = {s: s / 6 for s in range(1, 6)}
for s in range(1, 6):
    assert abs(mc[s] - truth[s]) < 0.02, (s, mc[s])
# more data, less error (on average)
err = lambda V: sum(abs(V[s] - truth[s]) for s in range(1, 6))
small = sum(err(mc_values(200, seed)) for seed in range(10)) / 10
big = sum(err(mc_values(5000, seed)) for seed in range(10)) / 10
assert big < small
""",
],
"hint": "In mc_values, walk each episode backwards: g = r + gamma*g, then update the running mean for that state.",
},
}

def place(m1_topics):
    """Insert the practice topics after their theory lessons."""
    out = []
    for t in m1_topics:
        out.append(t)
        if t["title"].startswith("1.5 The MDP"):
            out.append(LOOP)
        if t["title"].startswith("1.7 Why"):
            out.append(BANDIT)
        if t["title"].startswith("1.8 Value Functions"):
            out += [GRID, MC]
    return out
