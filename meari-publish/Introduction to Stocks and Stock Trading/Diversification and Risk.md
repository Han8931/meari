---
created: "2026-06-18"
id: diversification-and-risk
source: meari-course
study:
  answer: |
    Diversification means spreading your money across many different investments
    instead of putting it all into one. The old saying captures it well: do not
    put all your eggs in one basket. If you own a single stock and that company
    fails, you can lose everything. If you own fifty companies and one fails, the
    damage is small because the others cushion the blow.

    Risk in the stock market comes in two broad flavors. Company-specific risk,
    sometimes called unsystematic risk, is the danger tied to one business: a bad
    product, a scandal, or poor management. The good news is that this kind of
    risk can be largely diversified away. If you own many companies across
    different industries, one disaster barely dents your total.

    Systematic risk, also called market risk, affects nearly all stocks at once,
    such as a recession, a war, or a financial crisis. Diversification cannot
    erase this, because almost everything falls together. You manage it instead
    through time, patience, and not investing money you will need soon.

    For a beginner, the practical lesson is simple: spread your money widely
    across many companies and sectors so that no single failure can ruin you, and
    accept that broad market swings are part of the deal.
  kind: essay
  prompt: Explain what diversification is and how it relates to company-specific risk versus systematic risk.
subject: Introduction to Stocks and Stock Trading
title: Diversification and Risk
---

## Quick Summary
Diversification means spreading your money across many different stocks and sectors instead of betting everything on one. This protects you from the damage when a single company fails. There are two kinds of risk: company-specific risk, which diversification reduces, and overall market risk, which it cannot.

You have probably heard the phrase, "don't put all your eggs in one basket." That is the entire idea behind **diversification**, and it is one of the most important habits a beginner can learn.

Imagine you put your whole \$5,000 into a single company's stock. If that company thrives, great. But if it stumbles, releases a bad product, or even goes bankrupt, your \$5,000 could shrink dramatically or vanish. You have tied your fate to one roll of the dice.

Now imagine instead you spread that \$5,000 across 50 different companies in different industries, say a bit in technology, some in healthcare, some in food, some in energy. If one of those companies collapses, you lose only a small slice, maybe \$100, and the other 49 carry on. The pain is real but survivable. That is the protective power of diversification: it does not boost your luck, it limits your downside.

To understand why this works, it helps to know that risk comes in two broad types.

**Company-specific risk** (sometimes called *unsystematic risk*) is the danger that belongs to one particular business: a factory fire, a lawsuit, a management blunder. The wonderful thing is that this risk can be largely **diversified away**. Spread across many companies, a single firm's bad luck barely registers in your total.

**Systematic risk** (also called *market risk*) is the danger that hits nearly all stocks at the same time: a recession, a war, a financial panic. When the whole market drops, owning 50 stocks instead of one does not save you, because almost everything falls together. Diversification cannot remove this kind of risk. You manage it differently, through patience, a long time horizon, and never investing money you will soon need.

The practical takeaway for a beginner is clear: own many things, across many sectors, so no single failure can wreck you. The easiest way to do this without picking dozens of stocks yourself is to use a fund, which we cover in [[Index Funds and ETFs for Beginners]].

## Going deeper

### Analogy: an umbrella and sunscreen seller

A shop selling only umbrellas does well in rainy years and badly in sunny ones.
A shop selling both umbrellas and sunscreen earns steadily in any weather. Owning
companies that don't all struggle at the same time smooths your results.

### The maths behind "many baskets"

For *n* stocks held in equal amounts, each with volatility σ and average
correlation ρ between pairs, the portfolio's variance is

```text
σ_p² = σ²/n + (1 − 1/n) · ρ · σ²
```

* The first term (company-specific risk) **shrinks as n grows**.
* The second term (market risk) **never goes below ρσ²**, however many stocks you
  own.

**Worked example.** σ = 30%, ρ = 0.3:

| Stocks | Portfolio volatility |
|---|---|
| 1 | 30.0% |
| 10 | 18.2% |
| 30 | 17.1% |
| ∞ | 16.4% (= 30% × √0.3) |

Most of the benefit comes from the first 20–30 holdings; after that you're mostly
left with market risk — exactly the two kinds of risk in this lesson.

**Try it:** *Practice — Why Diversification Works* computes and simulates this.
