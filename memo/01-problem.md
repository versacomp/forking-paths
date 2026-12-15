# 1. The problem: the best backtest is usually the luckiest

**Most impressive backtests on a strategy-sharing platform are false positives.** Very few are
faked. They come from ordinary, honest research: try a variant, look at the result, adjust, try
again, publish the best one.

Each variant is a trial: a longer lookback, a tighter filter, a narrower universe. Run enough and
one will look excellent whether or not anything real is underneath. The published backtest is the
winner of a search, and the search is invisible.

## How big the effect is

The [demo](../demo/) makes this concrete. It generates 200 strategies from pure noise, with no
edge by construction, and keeps the best one. That winner has an annualized Sharpe of 1.47. Scored
as if it were the only strategy tried, its Probabilistic Sharpe Ratio is 0.999: a clear pass.

Nothing is there. The 1.47 is what the best of 200 coin-flip strategies looks like, and searching
is what building a strategy is.

## The fix exists, and it needs one number

Statistics already has the corrections. The Probabilistic Sharpe Ratio (Bailey & López de Prado,
2012) adjusts a Sharpe ratio for sample length and non-normal returns, but it scores one strategy
as if it were the only one tried. That is why the demo's winner passes it. The Deflated Sharpe
Ratio (Bailey & López de Prado, 2014) adds the search: it asks how good the winner would look by
luck alone, given how many tries came before it. Family-wise nulls do the same for a grid of
parameter cells.

Every correction for the search needs the same input: **how many trials came before this one.**
That is the number nobody can report reliably.

## Why a self-reported count can't be trusted

Asking authors for their trial count doesn't work, mostly not because of bad faith.

- **People forget.** The variant abandoned last month, the edits made before the grid was frozen.
  The search lives in the researcher's head.
- **The incentive points one way.** A smaller count gives a better corrected score. Nobody has a
  reason to round up.
- **There is no shared definition.** Does renaming a rule count? Every author answers
  differently.
- **AI agents remove the last brake.** A person gets tired after twenty variants. An agent can run
  thousands in an afternoon, and nobody is counting unless the system counts for them.

## I learned this the hard way

I build Ophir, a private trading platform with an ML backtester and an AI agent that waits for
human approval before it acts. Across more than 25 research premises, I ran ideas through a
validation gate that grew stricter as I went. No idea survives the gate as it stands now.

The instructive part is how it got that strict. Several ideas first *passed* the checks in place
at the time: an opening-range breakout with 4 of 36 cells clearing a per-cell test, a daily FX
reversion with 5 of 25. Each was overturned by a test I added afterwards: a family-wise null in one
case, a count of independent observations in the other. The checks were refined one miss at a
time, and every one of them only ever saw a single study. None could see the whole search, because
the count of everything I had tried was recorded nowhere. That cross-study blind spot is the one no
amount of within-study refinement reaches. The cases are in
[`../evidence/field-notes.md`](../evidence/field-notes.md).

If one careful person's checks needed that many repairs, a platform where many authors and agents
search in parallel needs the count that none of those checks could see.

## Why this matters for a methodology platform

For a platform positioned as the source of verified investment logic that agents consult before
they act, trust is the product. A false positive there doesn't fool one reader. It gets followed,
remixed and called by agents at machine speed. The question is who can know how big the search
was.

---

Next: [2. The insight: version history is the trial ledger](02-insight.md)
