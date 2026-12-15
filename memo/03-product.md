# 3. The product: a validation receipt

**Every published version of a methodology carries a validation receipt:** its headline
performance, the same performance corrected for the search the platform actually observed, and how
complete that record is. The mockup is in
[`../mockups/validation-receipt.md`](../mockups/validation-receipt.md).

Four pieces make up the product: the receipt, the trial ledger behind it, trial budgets for
agents, and a human publish gate.

## The receipt

| Field                                  | What it shows                                                                                         |
| -------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Headline metric**                    | The backtest Sharpe the author would show anyway.                                                     |
| **Corrected metric**                   | Deflated Sharpe: how confident we can be that the true Sharpe exceeds the best that luck alone would produce, with a plain verdict. |
| **Observed trials / effective trials** | The raw count from the history, and the number of independent trials after clustering correlated ones. |
| **Ledger completeness**                | How much of the history the platform saw natively, versus imported or squashed.                       |
| **Held-out result**                    | Performance on a period the search didn't use, and whether it agrees in sign with training.           |
| **Validation methods applied**         | Which checks ran: deflation, both-blocks, family-wise null, demeaning, independent observations.       |
| **Publish sign-off**                   | Who approved publishing, and that they saw this receipt when they did.                                |

**Why two trial counts.** Twenty parameter tweaks of one idea are not twenty independent tries;
their returns move together. Deflating by the raw count would punish careful tuning. So the receipt
clusters correlated trials, as the Deflated Sharpe literature does, deflates by the effective
count, and shows both numbers so nobody has to take the clustering on faith. (Case 2 in
[`../evidence/field-notes.md`](../evidence/field-notes.md) is the same lesson for observations.)

**Decisions:**

- **The corrected metric drives the verdict.** The headline stays visible; the verdict reads from
  the corrected number.
- **The held-out period is one the author can't search on.** At launch, the record after
  publishing. Later, a recent window the platform withholds from working-copy backtests and scores
  only at publish time.
- **Receipts are per published version; the ledger is per lineage.** A new version doesn't reset
  the count. If one version failed and the author tuned until the next passed, those trials are on
  the next receipt.

## The trial ledger

An append-only record per lineage, fed by version history as described in
[2. The insight](02-insight.md). Each entry holds a version reference, its parent, whether it
counts as a trial, its backtest Sharpe, and whether it was native or imported. Rule contents are
never needed. Part 2 of [`../pseudocode/validation-gate.md`](../pseudocode/validation-gate.md)
sketches it.

## Trial budgets for agents

Agents can run far more trials than people, so they get a budget per lineage.

- Exploration stays free within it, and every spend lands in the ledger.
- Hitting the budget pauses the agent and asks a person whether to extend it, with the current
  receipt attached.

**Decision: budgets cap the search, not the result.** A large search isn't forbidden. It is
counted, and the bar rises with it.

## The human publish gate

An agent can draft, backtest and propose. It cannot publish on its own. A person approves, with the
receipt in front of them, and the sign-off is recorded on the receipt.

This is a pattern I trust from building Ophir, whose agent pauses for human approval before it
changes anything. Tilt Agent's public docs describe a similar pattern for tools ("Needs approval"
settings and change reviews). The gate extends it to publishing.

## How it appears

- **Listing card:** one compact badge beside the return the card already shows, such as
  *"Deflated: pass · N effective trials"* or, for the demo's winner, *"Not distinguishable from
  luck · 200 trials observed."*
- **Methodology page:** the full receipt per published version, linked to how each field is
  computed.
- **For agents:** structured fields, so an agent can filter on the corrected metric before it acts.
- **Index submission:** attached to the review automatically.

The agent view matters most. If agents consult the platform before touching portfolios, the
receipt is how they tell a searched-for fluke from a methodology worth acting on.

---

Previous: [2. The insight](02-insight.md) · Next: [4. Risks, gaming and honest limits](04-risks.md)
