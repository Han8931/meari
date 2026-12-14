---
created: "2026-06-16"
id: utility-indifference-curves-and-consumer-choice
source: meari-course
study:
  answer: 'A utility-maximizing consumer allocates a fixed budget so that the marginal utility per dollar is equal across all goods: MU_x/P_x = MU_y/P_y. If a $4 coffee delivers 40 utils (10 per dollar) while an $8 sandwich delivers 64 utils (8 per dollar), the consumer should buy more coffee and less sandwich; as they do, diminishing marginal utility lowers coffee''s MU and raises the sandwich''s until the ratios equalize. Graphically, this is where the budget line is tangent to the highest reachable indifference curve, so the marginal rate of substitution equals the price ratio. When a price changes, two forces act: the substitution effect (the good is now relatively cheaper, so buy more of it) and the income effect (real purchasing power changes). For normal goods these reinforce each other; for inferior goods the income effect partly offsets the substitution effect. This framework explains news stories about consumers "trading down" to cheaper brands when prices rise, and why demand curves usually slope downward.'
  kind: essay
  prompt: Using the utility-maximizing condition, explain how a consumer reallocates spending when the price of one good rises, and decompose the response into substitution and income effects.
subject: Economics (Intermediate)
title: Utility, Indifference Curves, and Consumer Choice
---

## Quick Summary
A utility-maximizing consumer allocates a fixed budget so that the marginal utility per dollar is equal across all goods: MU_x/P_x = MU_y/P_y. If a $4 coffee delivers 40 utils (10 per dollar) while an $8 sandwich delivers 64 utils (8 per dollar), the consumer should buy more coffee and less sandwich; as they do, diminishing marginal utility lowers coffee's MU and raises the sandwich's until the ratios equalize.

When economists model how people choose, they start with **utility**: a numerical stand-in for the satisfaction a person gets from consuming goods. We rarely care about the absolute number of "utils." What matters is **marginal utility (MU)** — the extra satisfaction from one more unit. The first slice of pizza when you are hungry is glorious; the fifth is merely fine; the eighth might make you queasy. This pattern, **diminishing marginal utility**, is one of the most reliable regularities in economics, and it quietly underlies the downward slope of nearly every demand curve.

Consumers face a **budget constraint**: limited income spread over goods with given prices. If you have $40 and coffee costs $4 while sandwiches cost $8, every sandwich you buy costs you two coffees. The budget line plots all affordable combinations, and its slope is the **price ratio** ($8/$4 = 2). A price change pivots this line; an income change shifts it in or out without changing the slope.

To represent preferences, economists use **indifference curves** — sets of bundles that deliver equal satisfaction. They slope downward (give up one good, gain another) and bow toward the origin because of diminishing marginal utility. The slope of an indifference curve is the **marginal rate of substitution (MRS)**, the rate at which you'll willingly trade one good for another while staying equally happy.

The optimal choice sits where the budget line is **tangent** to the highest attainable indifference curve. At that point the MRS equals the price ratio, which is algebraically the same as the **utility-maximizing condition**:

- MU_x / P_x = MU_y / P_y for every pair of goods.
- In words: the **marginal utility per dollar** is equalized across all purchases.

```text
Good Y
  |
  |      higher utility
  |          )
  |       )  *  optimum: MRS = price ratio
  |    )    /
  |  )     /  budget line
  |_______/________________ Good X
```

Why must this hold? Suppose coffee gives 10 utils per dollar and sandwiches only 8. Shifting a dollar from sandwiches to coffee gains 10 and loses 8 — a net gain. You keep doing this, but diminishing MU pushes coffee's per-dollar value down and the sandwich's up until they meet. No further reshuffling helps; you are at the optimum.

Now consider a price change, the heart of demand analysis. When coffee's price rises, two distinct forces move your choice:

- **Substitution effect:** coffee is now relatively more expensive than tea or sandwiches, so you lean away from it even at unchanged purchasing power.
- **Income effect:** the price rise makes you effectively poorer, shrinking what your money buys overall.

For a **normal good**, both effects reduce coffee consumption; for an **inferior good** (think instant noodles), the income effect pushes the other way, because feeling poorer makes you buy *more* of it.

| Price of coffee rises | Direction | News-reading translation |
|---|---|---|
| Substitution effect | Buy less coffee because it is relatively expensive. | Switch from coffee shops to home brewing, or from branded goods to store brands. |
| Income effect | For normal goods, buy less because purchasing power fell. | Inflation makes households feel poorer, so discretionary spending weakens. |

This decomposition is exactly what's happening when news reports describe shoppers "trading down" to store brands during inflation: the substitution effect dominates as relative prices shift. See [[Consumer and Producer Surplus]] for how these individual choices aggregate into measures of market welfare, and [[Behavioral Economics and Market Anomalies]] for cases where real consumers deviate from this tidy optimization.

## Going deeper

### Analogy: splitting a gift card

You have a \$100 card for coffee and books. The best split is reached when the
**last dollar** spent on coffee brings as much happiness as the last dollar
spent on books. If books gave more per dollar, you'd move a dollar from coffee
to books, until the two are equal.

### Worked example: a Cobb-Douglas consumer

Utility **U = x^0.5 · y^0.5**, income \$100, price of x \$2, price of y \$5.
For this utility function the consumer spends a fixed share of income on each
good (here half each):

```text
x* = 0.5 × 100 / 2 = 25        y* = 0.5 × 100 / 5 = 10
```

Check the **equal marginal utility per dollar** condition:

```text
MUx / Px = 0.5 × √(y/x) / 2 = 0.5 × √0.4 / 2 ≈ 0.158
MUy / Py = 0.5 × √(x/y) / 5 = 0.5 × √2.5 / 5 ≈ 0.158   ✓
```

At this point the indifference curve is **tangent** to the budget line:
MRS = Px / Py = 0.4.

### Income and substitution effects

If the price of x doubles to \$4, then x* = 12.5. Part of that fall is the
**substitution effect** (x is now relatively dearer than y). Part is the
**income effect** (the same \$100 buys less overall). For an inferior good the
income effect pushes the other way.
