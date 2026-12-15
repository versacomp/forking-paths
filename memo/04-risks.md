# 4. Risks, gaming and honest limits

A receipt that can be gamed is worse than none, because it lends false confidence. So the first
question is how an author would beat it.

## Gaming, and what stops it

**Squashing history or working off-platform.** Run the search elsewhere and import only the
winner, or collapse many edits into one. The ledger would see one trial.

Forbidding this is impossible, so the receipt shows it instead. **Ledger completeness** reports how
much history was native to the platform versus imported or squashed. Three observed trials with
full native history read very differently from one trial on an imported history. The verdict can
require a minimum completeness to show a pass.

**Pre-registration earns the strongest badge.** An author registers a hypothesis and a fixed test
plan before running it, and the platform timestamps it. A small, declared search beats any
after-the-fact count, and it gives off-platform researchers an honest way in.

**Starting a fresh lineage.** Copying rules into a new methodology to reset the count. The platform
flags new work whose rules or returns closely match the same author's earlier work, and links the
lineages. A missed link shows up as lower completeness, not a hidden pass. Padding a lineage with
near-duplicates doesn't help either: the Sharpe spread used for deflation is measured across
clusters, not raw trials, so copies can't shrink it.

**Spreading an agent's search across accounts.** Budgets and ledgers attach to the agent's operator
and workspace, not only to the publishing account.

## Deciding what counts as a trial

The most important design decision, and easy to get wrong either way. Count only published
versions and the receipt sees nothing but the winner. Count every save and authors are punished for
fixing typos.

**Decision: a trial is a distinct rule set whose backtest result was observed.** The platform
fingerprints rules and parameters. Cosmetic edits and re-runs of an unchanged rule set add nothing.
Correlated tweaks cluster into effective trials, so careful tuning isn't over-penalized. Every
receipt links to this definition.

## Privacy of private work

**Decision: counts, not contents, feed the receipt.** A private working copy contributes the number
of trials and the spread of their backtest Sharpes. Rules, parameters and abandoned ideas never
appear on a receipt. It says *how much* was searched, never *what*.

## The cold-start cost

The honest number is lower. A methodology with a receipt will look worse, at first, than the same
methodology elsewhere with a raw backtest, and early adopters pay that cost. Three things offset
it:

- **Opt-in first** (see [5. Rollout](05-rollout.md)), so authors who want the credibility choose it.
- **Agents as the audience.** An agent filtering on a corrected metric prefers the receipt. As
  agents consult more methodologies, the incentive turns around.
- **The badge as a trust asset.** "Passed after 350 observed trials" is a stronger claim than a bare
  Sharpe, and serious authors will want to make it.

## Discouraging exploration

If every trial costs something, authors may explore less, or elsewhere.

**Decision: exploration is free and private; only publishing reads the count.** Nobody sees a
trial count until something is published, and pre-registration offers a strong claim without a
large search.

## Honest limits

- **A receipt reduces false positives. It does not certify future returns.** A methodology can pass
  every check and still stop working when markets change. The receipt says so in plain words.
- **Effective trials are an estimate.** Clustering involves judgment; showing both counts keeps it
  checkable.
- **Unlikely to be luck is not the same as good.** The receipt doesn't say a strategy is sensible,
  cheap to trade or suitable for anyone.
- **Not every check generalizes.** Demeaning and independent-observation counting depend on the
  asset and holding period, so the receipt lists which methods ran instead of implying one
  universal test.

The checks in [`../evidence/field-notes.md`](../evidence/field-notes.md) were refined one miss at
a time, and each only ever saw one study. The ledger closes that cross-study blind spot. It doesn't
make the gate infallible, and it wouldn't have caught every miss there on its own.

---

Previous: [3. The product](03-product.md) · Next: [5. Rollout and metrics](05-rollout.md)
