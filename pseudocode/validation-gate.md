# The validation gate, generalized

Two parts, kept apart on purpose.

- **Part 1 is what Ophir does today.** Every check runs *inside one study*, applied study by
  study; not every check applies to every asset.
- **Part 2 is the proposal.** A trial ledger that persists *across* studies, fed by version
  history. Ophir does not have this.

The names are generic. This is a sketch of the logic, not Ophir's code.

---

## Part 1: What Ophir does today

One study is a grid of cells (parameter combinations, or feature and horizon pairs). Each cell
produces a return series, split into a training block and a held-out block.

```text
Trial:
    cell_id
    signal             # the rule's position per observation: long, short or flat
    forward_returns    # what the instrument did next, train and held-out blocks

Gate.evaluate(study):

    # 1. Score against drift, not against zero.
    #    On a trending asset, an always-long rule looks like skill.
    #    The full-sample mean is an evaluation benchmark, not a forecast: it says
    #    what holding the asset earned over this window, so nothing is traded on it.
    for trial in study.trials:
        drift = mean(trial.forward_returns)
        trial.train_returns   = trial.signal.train   * (trial.forward_returns.train   - drift)
        trial.heldout_returns = trial.signal.heldout * (trial.forward_returns.heldout - drift)

    # 2. Count independent observations, not rows.
    #    Overlapping multi-day holding periods share most of their days.
    for trial in study.trials:
        trial.train_obs   = non_overlapping(trial.train_returns,   step = holding_period)
        trial.heldout_obs = non_overlapping(trial.heldout_returns, step = holding_period)

    # 3. Both blocks must clear the bar, with the same sign.
    #    A held-out win on a losing training block is a lucky draw.
    candidates = [t for t in study.trials
                  if abs(sharpe(t.train_obs))   >= BAR
                 and abs(sharpe(t.heldout_obs)) >= BAR
                 and sign(t.train_obs) == sign(t.heldout_obs)]

    # 4. Family-wise null over every cell in this study.
    #    Ask how good the BEST cell looks when nothing has an edge.
    #    score(t) = abs(sharpe(t.train_obs ++ t.heldout_obs)); score(t, flips) is the
    #    same with the null's random sign flips applied. abs, because a consistent loser
    #    can be traded inverted.
    null_best = []
    repeat N_PERMUTATIONS times:
        flips = random_signs(per_block)     # one shared draw, applied to every cell;
                                            # shuffled in blocks where returns overlap
        null_best.append(max(score(t, flips) for t in study.trials))
    floor = percentile(null_best, 95)

    passers = [t for t in candidates if score(t) > floor]
    return passers

# 5. A human approves before the agent acts.
Agent.propose(action):
    if action.changes_state:                # orders, cancels, flattening
        wait_for(human_approval(action))
    execute(action)
```

Each step was added after, or in anticipation of, a specific miss. The cases are in
[`../evidence/field-notes.md`](../evidence/field-notes.md).

**The limit.** Step 4 corrects for the cells in *this* grid. It knows nothing about the previous
study, the variant abandoned last month, or the edits made before the grid was frozen. The
search history lived in the researcher's head.

---

## Part 2: What the platform would add (the proposal)

Ophir does not do this. It is what a platform that records every edit to a methodology's version
history could do, because it would see every trial.

```text
Ledger:                                     # one per methodology lineage, append-only
    entries: list of LedgerEntry

LedgerEntry:
    version_id                              # a commit, fork or branch tip
    parent_id
    is_trial                                # distinct rule set with an observed result
    headline_sharpe
    origin                                  # native to the platform, or imported history

on version_committed(version):
    if is_trial(version):                   # new rule set, backtest run: not cosmetic, not a re-run
        ledger.append(LedgerEntry(version, ...))

Gate.receipt(methodology):
    trials       = ledger.trials_for(methodology.lineage)      # forks and branches included
    raw_count    = len(trials)
    clusters     = cluster_correlated(trials)                  # tweaks of one idea count once-ish
    effective    = len(clusters)
    # Spread over cluster representatives, not raw trials: padding a lineage with
    # near-duplicates would shrink it, lower the luck bar and ease a pass.
    sr_variance  = variance(c.representative_sharpe for c in clusters)

    # Deflated Sharpe Ratio (Bailey & López de Prado, 2014):
    # how confident we can be that the true Sharpe exceeds the best that luck alone would
    # produce across `effective` tries.
    corrected    = deflated_sharpe(methodology.headline_sharpe, effective, sr_variance,
                                   methodology.sample_length, skew, kurtosis)

    completeness = native_entries(trials) / raw_count          # imported or squashed history lowers it

    return Receipt(headline        = methodology.headline_sharpe,
                   corrected       = corrected,
                   trials_observed = raw_count,
                   trials_effective= effective,
                   completeness    = completeness,
                   # Pending at publish. Part 1 checks feed "methods applied", not this field.
                   heldout         = post_publish_record(methodology.version),
                   signed_off_by   = human_publish_approval(methodology))
```

What changes: Part 1 stays as it is, and the trial count stops depending on what the author
remembers or chooses to report. The [`../demo/`](../demo/) shows the effect on pure noise: a best
of 200 with a headline Sharpe of 1.47 passes when one trial is reported, and fails once the 200
trials recorded in git are counted.
