---
created: "2026-06-16"
id: game-theory-and-strategic-behavior
source: meari-course
study:
  answer: 'Game theory analyzes situations where each player''s best move depends on what others do. A dominant strategy is one that pays best regardless of rivals'' choices; a Nash equilibrium is a state where no player can gain by unilaterally deviating. The prisoner''s dilemma shows the core tension: two firms each have a dominant strategy to cut prices (or cheat), so both end up worse off than if they had cooperated. OPEC is a live dilemma — every member gains by quietly pumping above quota, which is why the cartel keeps fracturing and oil prices swing. The key escape hatch is repetition. In repeated games, strategies like tit-for-tat let cooperation emerge because today''s betrayal invites tomorrow''s punishment, making the long-run cost of cheating exceed the short-run gain. The same logic frames arms races (each side arms because the other might) and climate negotiations (every nation prefers others to cut emissions). Reading news through this lens, a "price war," a "production cut deal," or a "stalemate at the climate summit" are all the same structural problem: individually rational choices producing a collectively bad outcome unless enforcement or repeated interaction sustains trust.'
  kind: essay
  prompt: Using the prisoner's dilemma and the logic of repeated games, explain why cartels like OPEC and international climate agreements are inherently unstable, and what conditions make cooperation more likely to survive.
subject: Economics (Intermediate)
title: Game Theory and Strategic Behavior
---

## Quick Summary
Game theory analyzes situations where each player's best move depends on what others do. A dominant strategy is one that pays best regardless of rivals' choices; a Nash equilibrium is a state where no player can gain by unilaterally deviating. The prisoner's dilemma shows the core tension: two firms each have a dominant strategy to cut prices (or cheat), so both end up worse off than if they had cooperated.

When you read that two airlines are locked in a **price war**, or that OPEC members are quietly "cheating" on their quotas, you are watching **game theory** in action. Game theory is the study of **strategic behavior** — situations where the best thing for you to do depends on what everyone else is doing. Unlike the supply-and-demand world where a single buyer is too small to matter, here each player is big enough that they must anticipate one another. This is the natural home for **oligopolies**, which you met in [[Monopolistic Competition and Oligopoly]].

The simplest tool is the **dominant strategy**: a choice that gives you the best payoff *no matter what your rivals do*. If you have one, you should always play it. The trouble is that when everyone plays their dominant strategy, the group can end up worse off than if they had coordinated. This is the famous **prisoner's dilemma**. Imagine two firms, A and B, each deciding whether to charge a high price or a low one:

- If both charge high, each earns $10M.
- If both charge low, each earns $4M.
- If one undercuts while the other holds high, the cheater earns $14M and the loyal firm earns just $1M.

For each firm, "charge low" is dominant: whatever the rival does, undercutting pays more. So both cut, both earn $4M, and the cooperative $10M outcome evaporates. The low-low outcome is a **Nash equilibrium** — a state where neither player can do better by changing *only* their own move. Notice the Nash equilibrium here is not the best outcome; it is simply stable.

**Cartels** are this dilemma writ large. OPEC sets production quotas to keep oil prices high, but each member has a dominant temptation to pump a little extra and sell into those high prices. When enough members cheat, output rises, and prices crash — which is exactly why oil headlines lurch between "OPEC+ agrees to cuts" and "deal in tatters as members exceed quotas." The cartel is fighting the gravity of its own payoff structure.

So why does cooperation ever survive? The answer is **repetition**. A one-shot prisoner's dilemma almost guarantees betrayal, but most real rivalries are **repeated games** played month after month. When the game repeats, you can punish a cheater tomorrow for defecting today. The simple strategy **tit-for-tat** — cooperate first, then mirror whatever your rival just did — is remarkably effective: it rewards loyalty and retaliates against betrayal quickly enough that the long-run cost of cheating outweighs the one-time gain. Cooperation becomes self-enforcing when:

- the game is expected to continue (a "long shadow of the future"),
- cheating is quickly detected, and
- the punishment is credible and painful.

The same structure shows up far beyond business. An **arms race** is a prisoner's dilemma where each nation arms because the other might, and both end up poorer and no safer. **Climate negotiations** are a global commons version: every country would prefer that *others* bear the cost of cutting emissions, so summits drift toward inaction unless binding commitments and monitoring change the payoffs. When you read about a "stalemate," a "breakthrough deal," or "free-riders" in such talks, you are reading about whether the players have found a way to convert a one-shot dilemma into a cooperative repeated game.

The practical news-literacy takeaway: whenever a story describes rivals who would *all* be better off cooperating but keep undercutting each other, look for the dilemma. Then ask the diagnostic question — *what would make defection too costly?* Detection, repetition, and credible enforcement are the levers, and their presence or absence usually predicts whether the deal, truce, or treaty will hold.

## Going deeper

### Analogy: two cafés on the same street

Both would earn more if neither ran discounts. But whatever the other does,
discounting wins you customers, so both discount and both earn less. That
trap is the **prisoner's dilemma**.

### Worked example: payoffs (row player, column player)

| | Cooperate | Defect |
|---|---|---|
| **Cooperate** | 3, 3 | 0, 5 |
| **Defect** | 5, 0 | 1, 1 |

* If the other cooperates, defecting pays 5 > 3. If the other defects,
  defecting pays 1 > 0. **Defect is a dominant strategy.**
* The **Nash equilibrium** is (Defect, Defect) with 1 each, though (Cooperate,
  Cooperate) would give 3 each.

### Repetition changes everything

Over 10 rounds:

| Match | Totals |
|---|---|
| Tit-for-tat vs Tit-for-tat | 30, 30 |
| Tit-for-tat vs Always-defect | 9, 14 |
| Always-defect vs Always-defect | 10, 10 |

Tit-for-tat never "wins" a single match, but in a tournament of many
strategies it earns a lot, because it does very well with cooperators and loses
little to defectors. You'll run such a tournament in the exercise.
