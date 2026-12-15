# 2. The insight: version history is the trial ledger

**A platform that hosts the version history of a methodology already observes the number every
correction needs.** Each saved change that alters a backtest is a trial. The history of a
methodology, its edits, remixes and published versions, is a multiple-testing ledger that writes
itself.

Nobody has to report a trial count. The platform reads it off the history.

## Mapping the history to trials

Tilt's public docs describe a working copy that the author keeps editing and published versions
that others see, and its public description talks about people and agents who author, remix and
publish strategies. How much of the working-copy history is kept today isn't public, so the mapping
below is written in generic terms and assumes that history can be recorded.

| Event in the methodology's history                     | Counts as a trial?                                   |
| ------------------------------------------------------ | ---------------------------------------------------- |
| Edit to rules or parameters that changes the backtest  | Yes                                                  |
| Backtest run on a new rule set                         | Yes, once per distinct rule set                      |
| Re-running an unchanged rule set                       | No: same rules, same trial                           |
| Name, description or note edit                         | No: cosmetic                                         |
| Remix (a copy that starts its own line of edits)       | Yes for new edits; inherits the parent's count       |
| Branch or fork explored and abandoned                  | Yes: abandoned variants are the trials that matter most |
| Published version                                      | The candidate being scored, against everything above |

The rule of thumb: **if the backtest result could change, it's a trial.** That is checkable by
the platform, because the platform runs the backtest.

The abandoned variants matter most. They are exactly what an author forgets, and exactly what
inflates the winner.

## What the math is, and what's new

The statistics are not mine. The Probabilistic Sharpe Ratio (Bailey & López de Prado, 2012)
corrects a Sharpe ratio for sample length and non-normal returns. The Deflated Sharpe Ratio
(Bailey & López de Prado, 2014) adds the number of trials behind it. The wider multiple-testing
literature has made the same point for decades. Later work in the same line clusters correlated
trials into an effective number of independent ones, which the receipt also uses.

**The contribution here is the product mechanism:** use the platform's own version history as the
trial ledger, so the number the math needs stops being self-reported.

## Seeing it work

The [demo](../demo/) does this in miniature. It commits 200 pure-noise strategies to a real git
repository, picks the best, and reads the trial count back **from git**, not from the script's own
variable:

```text
  What the author shows
  Headline Sharpe (annual):   1.47
  PSR, 1 trial reported:      0.999   [PASS]

  What the platform knows
  Trials observed in history: 200
  Deflated Sharpe (DSR):      0.680   [FAIL]
  Verdict:                    not distinguishable from luck
```

Same strategy, same returns. The only thing that changed is who supplied the trial count.

## Where this comes from

Ophir, the platform I built, does the within-study half of this: both-blocks testing, a
family-wise null across a study's cells, demeaning, independent-observation counts. Those checks were
refined one miss at a time, and each only ever saw one study. Ophir does **not** have a ledger that
persists across studies. That ledger closes the cross-study blind spot the refinements can't
reach. See [`../pseudocode/validation-gate.md`](../pseudocode/validation-gate.md): Part 1 is what
Ophir does today, Part 2 is what a platform would add. The cases are in
[`../evidence/field-notes.md`](../evidence/field-notes.md).

## Why only a hosting platform can do this

- A backtesting library on a laptop sees every trial, but its numbers stay on the laptop and
  nobody else can trust them.
- A marketplace that only receives finished strategies sees the winner, never the search.
- A platform where the methodology is authored, backtested, versioned and published sees both:
  the whole search, and a public page to show it on.

That last kind is what Tilt describes itself as: GitHub for rules-based investment methodologies.
It could offer this where a standalone tool or a listings site can't.

---

Previous: [1. The problem](01-problem.md) · Next: [3. The product: a validation receipt](03-product.md)
