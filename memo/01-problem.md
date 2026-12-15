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

Statistics already has the corrections. The Probabilistic Sharpe Ratio and the Deflated Sharpe
Ratio (Bailey & López de Prado, 2012 and 2014) ask how good the winner would look by luck alone,
given how many tries came before it. Family-wise nulls do the same for a grid of parameter cells.

Every one of these corrections needs the same input: **how many trials came before this one.**
That is the number nobody reports honestly.

## Why a self-reported count can't be trusted

Asking authors for their trial count does not work, and mostly not because of bad faith.

- **People forget.** The variant abandoned last month, the edits made before the parameter grid
  was frozen, the idea tried in a different notebook. The search lives in the researcher's head,
  and heads are lossy.
- **The incentive points one way.** A smaller count gives a better corrected score. Nobody has a
  reason to round up.
- **There is no shared definition.** Does renaming a rule count? Does re-running the same rule on
  a new date range? Without a rule, every author answers differently.
- **AI agents remove the last brake.** A person gets tired after twenty variants. An agent can run
  thousands in an afternoon, and nobody is counting unless the system counts for them.

## I learned this the hard way

I build Ophir, a private trading platform with an ML backtester and an AI agent that waits for
human approval before it acts. Across more than 25 research premises, I ran ideas through a
validation gate that grew stricter as I went. No idea survives the gate as it stands now.

The instructive part is how it got that strict. Several ideas first *passed* the checks in place
at the time: an opening-range breakout with 4 of 36 cells clearing a per-cell test, a daily FX
reversion with 5 of 25. Each was overturned by a test I added afterwards. The checks were careful,
but each one only saw a single study. None of them could see the whole search, because the count
of everything I had tried was recorded nowhere. The cases are in
[`../evidence/field-notes.md`](../evidence/field-notes.md).

If one careful person's checks kept getting fooled by their own search, many authors and many
agents searching in parallel will be fooled more often.

## Why this matters for a methodology platform

The value of a marketplace of methodologies is trust: that a published result means something. For
a platform positioned as the source of verified investment logic that agents consult before they
act, that trust is the product. A false positive there doesn't fool one reader. It gets followed,
remixed and called by agents at machine speed.

So the question is not whether to correct for the search. It is who can know how big the search
was.

---

Next: [2. The insight: version history is the trial ledger](02-insight.md)
