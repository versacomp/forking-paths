# 5. Rollout and metrics

The rollout is built to answer one question before it asks anyone to trust the receipt: **does the
corrected metric actually predict which methodologies hold up after publishing?** If it doesn't,
the project stops in phase 0 and nobody outside the team ever saw a badge.

Each phase has leading metrics (weeks), lagging metrics (months) and a gate to the next.

## Phase 0: Shadow scoring (internal only)

Compute receipts for every published version, using whatever history exists. Show them to no one
outside the team.

- **Leading:** share of published versions with a computable receipt; ledger completeness across
  the catalog; cost and latency of scoring; how often observed and effective trial counts diverge,
  and by how much.
- **Lagging:** the gap between backtest and post-publish performance, split by corrected-metric
  band. The receipt is useful only if high-scoring methodologies decay less than low-scoring ones.
- **Gate:** the corrected metric separates post-publish decay better than the headline metric
  does. If not, stop or rework the method.

If the platform already tracks something similar internally, this phase becomes a calibration
exercise rather than a build.

## Phase 1: Opt-in badge

Authors can choose to show the receipt on their methodologies. Pre-registration launches here.

- **Leading:** opt-in rate, overall and among the most-followed authors; share of opt-ins that
  pass; pre-registration use; questions and disputes about how a trial was counted.
- **Lagging:** follower and usage conversion for badged versus unbadged methodologies with similar
  headline numbers; post-publish decay of badged methodologies.
- **Gate:** badged methodologies convert at least as well as unbadged ones, and disputes about trial
  counting are rare and resolvable from the published definition.

## Phase 2: Default on new publishes

Every new published version gets a receipt. Older versions keep their status until republished.

- **Leading:** publish rate (a guardrail, since a sharp drop means the receipt feels like a
  penalty); share of history arriving as imports or squashes (the main gaming signal);
  completeness distribution of new publishes; share using pre-registration.
- **Lagging:** across the marketplace, the backtest-to-live performance gap shrinks; follower
  retention on methodologies they chose by receipt; fewer methodologies quietly withdrawn after
  publishing.
- **Gate:** publish rate holds within an agreed band, and import share isn't rising faster than
  native authoring.

## Phase 3: Agent trial budgets and the publish gate

Agent sessions get trial budgets per lineage, and agent-authored versions need a human sign-off to
publish. The receipt becomes a structured field that agents can filter on.

- **Leading:** trials per agent-proposed publish; share of budget extensions approved; share of
  agent proposals a human declines at sign-off; share of agent queries that filter on the
  corrected metric.
- **Lagging:** post-publish decay of agent-authored versus human-authored methodologies; whether
  agent-heavy lineages show more false positives than human ones once corrected.
- **Gate:** none. This is the steady state, reviewed on the lagging metrics.

## Order and why

Shadow scoring first, because it is the only phase that can kill the idea cheaply. Opt-in before
default, because the cold-start cost lands on early adopters and they should choose it. Agent
budgets last, because they need a ledger and receipt that already work, though that is where the
payoff is largest.

## What I'd build first

1. Trial fingerprinting: a stable definition of "distinct rule set" and a hash for it.
2. The append-only ledger fed by version events, recording counts and Sharpe spread only.
3. A batch job that computes the receipt for every published version, for phase 0.

The statistics are a solved problem; the [demo](../demo/) computes the Deflated Sharpe Ratio in a
few dozen lines. The hard and valuable part is the ledger: deciding what counts, recording it
reliably and showing it honestly.

---

Previous: [4. Risks, gaming and honest limits](04-risks.md) · Back to [1. The problem](01-problem.md)
