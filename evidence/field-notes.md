# Field notes: four ideas that looked real

These cases come from building Ophir, a private trading platform with an ML backtester and an AI
agent that waits for human approval before it acts. Across more than 25 research premises, I tested trading
ideas against a validation gate that grew stricter as I went.

**The gate was not a fixed filter that caught everything.** In cases 1 and 2, and in the study
that opens case 3, an idea first *passed* the checks in place at the time, and a stricter test was
added after the miss. No idea survives the gate as it stands now. The checks were refined one miss
at a time, each only ever saw one study, and none could see the whole search. That cross-study
blind spot is the gap a trial ledger closes.

Only performance ratios, test statistics and pass counts appear here. Parameters and code stay
private.

---

## 1. Opening-range breakout (S&P 500 e-mini futures)

**Looked like.** A breakout rule traded off each session's opening range. On one-minute bars, a
sweep of 36 parameter combinations produced 4 that cleared every gate then in use: positive in
both the training block and the held-out block, above a permutation null, and still positive
after dropping the single best day. The best combination had a training Sharpe of +0.104. It was
the first result in the whole search to pass the held-out, null and best-day checks together with
a positive training block.

**What overturned it.** The permutation null was being applied one combination at a time. Built
that way, it was weak: it reduced to only two distinct shuffles, and it never compared the
winner to the best of 36. A
family-wise null asks the right question: *if none of the 36 had any edge, how good would the best
one look by luck?* Against that null, the best result sat well inside the range of chance. The
4 of 36 were a multiple-comparison artifact. The same rule on five-minute bars passed 0 of 36.

**Lesson for the product.** Correct for the whole family searched, not the cell reported. A
receipt that only knows about the winning cell cannot do this. It needs to know how many siblings
the winner had.

---

## 2. Daily mean reversion (euro FX micro futures)

**Looked like.** It looked like the first real edge of the search. A screen of 25 cells (5
lookbacks by 5 holding periods) found 5 that passed in both the training and held-out blocks,
against a shuffle null whose 95th percentile was 2. The passers formed a tidy cluster at long
lookbacks and long holding periods. The strongest cell had a training Sharpe of +0.486 and a
held-out Sharpe of +0.553, with the same sign in both.

**What overturned it.** The forward returns overlapped: a multi-week holding period measured
every day shares most of its days with its neighbours. About 189 training rows held only about 12
independent windows. Two fairer tests followed:

- A **block** permutation null, which keeps that overlap intact, raised the chance floor from 2
  to 4. The observed 5 now cleared it by one.
- Counting only **non-overlapping** trades, one cell of 25 survived, with t = 2.43 on just 12
  trades. One cell in 25 is about what chance alone produces. Another of the original passers
  fell to t = 0.87.

The idea was shelved, not built.

**Lesson for the product.** Count independent observations, not rows. The same rule applies to
trials: twenty parameter tweaks of one idea are not twenty independent tries, which is why a
receipt should report *effective* trials alongside the raw count.

---

## 3. Bollinger-band sweep (S&P 500 e-mini and euro FX micro futures)

**Looked like.** This check had already been learned once. An earlier study of intraday FX
momentum reported 2 passing cells. Both had a training Sharpe near zero and a large held-out
Sharpe from a small, overlapping held-out sample. Under the gate at the time, only the held-out
Sharpe had to clear the bar; training only had to point the same way. After that miss, it was
changed to require **both** blocks to clear it, and the 2 passes disappeared.

The Bollinger band fade then ran under the stricter gate. With default settings it scored a Sharpe
of -0.101 and a profit factor of 0.75 on S&P 500 e-mini futures over 41 days, and -0.107 and 0.74
on euro FX micro futures over 309 days. Before costs, the S&P profit factor was still 0.88, so there was
no gross edge to rescue. A pre-registered sweep of 36 combinations over 1,558 days passed 0 of 36.

**What overturned it.** Nothing needed overturning this time, and that is the point. In the sweep,
**13 of 36 combinations had a positive held-out result** while every one of them lost in
training. A naive "passes held-out" gate would have shipped 13 false
positives. The both-blocks requirement and the family-wise null
rejected all of them.

**Lesson for the product.** Require the result in both training and held-out data. A held-out
win on its own is one more draw from the same lottery, and across a big enough search some draws
win.

---

## 4. Daily momentum on an equity index (S&P 500 e-mini futures)

**Looked like.** A trend rule on about five years of daily bars, during which the index rose
roughly 74%. The momentum cells were long 58 to 69% of the time.

**What overturned it.** Scored the plain way, as signal direction times the next return, that long
tilt earns credit for the market's rise. It would even pass a block null and the both-blocks gate
honestly, because the drift is real and present in both blocks. It just isn't skill. A rule that
is always long scores perfectly well on a rising market. So this study **demeaned** forward
returns before scoring, removing the average drift. That step went in before the run, because
earlier daily studies had been on FX, which has no long-run trend, and the plain scoring was safe
there.

Demeaned, momentum passed 0 of 25 and reversion 0 of 25. Reversion did show a cluster in training
(training Sharpe 0.181 and 0.179 in two cells at long lookbacks and long
holding periods), but it flipped sign in held-out data (-0.142
for one of them). One momentum cell posted a held-out Sharpe of 0.124 on a negative training
block, the same lucky-block pattern from case 3, and the both-blocks gate rejected it.

**Lesson for the product.** Drift masquerades as skill. A receipt should score a methodology
against a benchmark that captures what you get for free, not against zero.

---

## What the four cases share

Most of these checks were added after a miss of the kind they guard against. Every one of them
works *inside a single study*: it corrects for the 36 cells in this sweep or the 25 in
that screen. None of them can see that the opening-range sweep, the FX reversion screen and the
Bollinger sweep were all part of one long search by one person. That count lived nowhere.

A platform that records every edit to a methodology's version history would observe it. See
[`../demo/`](../demo/) for a pure-noise strategy that looks excellent until the trials recorded in
git are counted, and [`../pseudocode/validation-gate.md`](../pseudocode/validation-gate.md) for
what Ophir checks today versus what the platform would add.
