---
created: "2026-12-14"
id: practice-game-theory-and-a-strategy-tournament
source: meari-course
study:
  answer: |-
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
  hint: A cell (r, c) is a Nash equilibrium if r is in best_responses(game, 0, c) and c is in best_responses(game, 1, r).
  kind: code
  lang: python
  prompt: |-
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
  starter: |-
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
  tests:
    - |-
      PD = {("C", "C"): (3, 3), ("C", "D"): (0, 5), ("D", "C"): (5, 0), ("D", "D"): (1, 1)}
      assert best_responses(PD, 0, "C") == {"D"} and best_responses(PD, 1, "D") == {"D"}
      assert nash_equilibria(PD) == [("D", "D")]
      assert dominant_strategy(PD, 0) == "D" and dominant_strategy(PD, 1) == "D"
    - |-
      # coordination game: two equilibria, no dominant strategy
      G = {("A", "A"): (2, 2), ("A", "B"): (0, 0), ("B", "A"): (0, 0), ("B", "B"): (1, 1)}
      assert nash_equilibria(G) == [("A", "A"), ("B", "B")] and dominant_strategy(G, 0) is None
      # matching pennies: no pure equilibrium
      M = {("H", "H"): (1, -1), ("H", "T"): (-1, 1), ("T", "H"): (-1, 1), ("T", "T"): (1, -1)}
      assert nash_equilibria(M) == []
    - |-
      PD = {("C", "C"): (3, 3), ("C", "D"): (0, 5), ("D", "C"): (5, 0), ("D", "D"): (1, 1)}
      assert play(tit_for_tat, tit_for_tat, PD, 10) == (30, 30)
      assert play(tit_for_tat, always_defect, PD, 10) == (9, 14)
      assert play(always_defect, always_defect, PD, 10) == (10, 10)
      assert play(grim, always_cooperate, PD, 5) == (15, 15)
      s = tournament({"tft": tit_for_tat, "grim": grim, "alld": always_defect,
                      "allc": always_cooperate, "tft2": tit_for_tat}, PD, 20)
      assert max(s, key=s.get) in ("tft", "grim", "tft2") and s["alld"] < s["tft"], s
    - |-
      assert hhi([40, 30, 20, 10]) == 3000 and hhi([40, 30, 30]) == 3400
      assert merger_delta(20, 10) == 400 and hhi([100]) == 10000
subject: Economics (Intermediate)
title: Practice - Game Theory and a Strategy Tournament
---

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
