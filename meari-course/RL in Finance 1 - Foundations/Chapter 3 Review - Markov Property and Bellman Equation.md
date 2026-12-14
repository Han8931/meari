---
id: "chapter-3-review-markov-property-and-bellman-equation"
source: "meari-course"
subject: "RL in Finance 1 - Foundations"
title: "Chapter 3 Review - Markov Property and Bellman Equation"
study:
  kind: "quiz"
  questions:
    - q: "A process's next price depends on the current price AND the direction of the last move. Which state makes it Markov with the least information while still giving the price?"
      choices:
        - "The current price X_t"
        - "The last move X_t − X_{t−1} alone"
        - "The pair (X_t, X_t − X_{t−1})"
        - "The full history X_0..X_t"
      answer: 2
      why: "The pair is Markov and lets us read the price; the last move alone loses the price, and the full history is Markov but not minimal."
    - q: "In the inventory example, why must the state include the on-order quantity β?"
      choices:
        - "Because holding cost depends on β"
        - "Because orders take 36 hours to arrive, so tomorrow's stock depends on what's in transit"
        - "To make the state space infinite"
        - "Because demand depends on β"
      answer: 1
      why: "With a lead time, what is on the truck determines tomorrow's available stock; without it the transitions are not Markov."
    - q: "What does the stationary distribution π describe?"
      choices:
        - "The distribution of the start state"
        - "The long-run fraction of time spent in each state"
        - "The value of each state"
        - "The probability of terminating"
      answer: 1
      why: "π satisfies π = πP: if the state is distributed as π it stays so, and it is the long-run occupancy of states."
    - q: "How is ℛ(s) obtained from ℛ_T(s, s')?"
      choices:
        - "Plain average of ℛ_T(s, ·) over next states"
        - "Σ_{s'} 𝒫(s, s')·ℛ_T(s, s')"
        - "max over s' of ℛ_T(s, s')"
        - "ℛ_T(s, s) only"
      answer: 1
      why: "ℛ(s) = E[R_{t+1} | S_t = s] weights each transition's expected reward by its probability."
    - q: "Which expression is the Bellman equation for an MRP?"
      choices:
        - "V(s) = ℛ(s) + γ Σ_{s'} 𝒫(s,s') V(s')"
        - "V(s) = max_{s'} ℛ_T(s,s')"
        - "V(s) = Σ_{s'} 𝒫(s,s') ℛ(s')"
        - "V(s) = ℛ(s) / (1 − γ)"
      answer: 0
      why: "Value now = expected immediate reward + discounted expected value of the next state."
    - q: "In the book's inventory numbers, (0,2) has the best immediate reward but (0,1) has the best value. What does this illustrate?"
      choices:
        - "A bug in the book"
        - "That γ must be 0"
        - "That long-run value can disagree with immediate reward, which is why we compute values"
        - "That the stationary distribution is uniform"
      answer: 2
      why: "Being in a state also determines where you go next; the value function accounts for all future consequences."
    - q: "TD(0) updates V(S_t) toward R_{t+1} + γ V(S_{t+1}). What is this idea called?"
      choices:
        - "Exploration"
        - "Bootstrapping: improving an estimate using another estimate"
        - "Stationarity"
        - "Currying"
      answer: 1
      why: "TD uses its own current estimate of the next state's value as part of the target — a sampled Bellman equation."
    - q: "When does solving V = (I − γP)⁻¹ℛ directly become impractical?"
      choices:
        - "When γ < 1"
        - "When there are terminal states"
        - "When the state space is very large (the solve is roughly cubic in the number of states)"
        - "When rewards are negative"
      answer: 2
      why: "Large state spaces force iterative (DP) and sampling-based (RL) methods instead of a direct linear solve."
---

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
