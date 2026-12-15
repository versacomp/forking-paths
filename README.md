# Forking paths

**The number every correction for search bias needs is how many variants were tried before the
winner, and nobody can report it reliably.** A platform that hosts the edit history of investment
methodologies can observe that number for itself, so it could put a search-corrected score on every
published strategy.

This is a product proposal for a methodology platform like Tilt: a **validation receipt** on each
published version, computed from a trial ledger that the edit history could write on its own, if
the platform keeps that history. It comes from building Ophir, a private trading platform with an
ML backtester and an AI agent that waits for human approval. Ophir's validation checks work within
a single study; the ledger across studies is the proposal, and Ophir appears here only as
generalized pseudocode.

## See it in one run

The demo commits 200 pure-noise strategies to a real git repository, picks the best one, and
reads the trial count back from git. Same strategy, same returns: the only thing that changes is
who supplies the trial count.

```text
================================================================
  FORKING PATHS - validation receipt
================================================================

  What the author shows
----------------------------------------------------------------
  Best strategy:              trial_0016
  Headline Sharpe (annual):   1.47
  PSR, 1 trial reported:      0.999   [PASS]

  What the platform knows
----------------------------------------------------------------
  Trials observed in history: 200
  Deflated Sharpe (DSR):      0.680   [FAIL]
  Verdict:                    not distinguishable from luck

================================================================
  Every strategy here is pure noise. Method: Bailey & Lopez de Prado
  (PSR 2012, Deflated Sharpe Ratio 2014).
================================================================
```

The statistics are prior art. The Probabilistic Sharpe Ratio (Bailey & López de Prado, 2012)
corrects for sample length and non-normal returns; the Deflated Sharpe Ratio (Bailey & López de
Prado, 2014) adds the trial count. What's new is where the count comes from: the platform's own
version history, not the author.

Why now: AI agents can run thousands of variants in an afternoon, so the count has to be kept by
the system, with trial budgets for agents and a person signing off before anything is published.
The obvious objection is that authors will simply search off-platform. They can, and it shows: an
imported or squashed history lowers the receipt's ledger-completeness score, so the missing search
is visible rather than hidden.

## The receipt

What a published methodology's page could show. An illustrative mockup using the demo's winner,
not a real methodology or a real Tilt page.

![Validation receipt mockup](mockups/validation-receipt.svg)

Text version: [`mockups/validation-receipt.md`](mockups/validation-receipt.md).

## Read on (about 30 minutes)

1. [The problem: the best backtest is usually the luckiest](memo/01-problem.md)
2. [The insight: version history is the trial ledger](memo/02-insight.md)
3. [The product: a validation receipt](memo/03-product.md)
4. [Risks, gaming and honest limits](memo/04-risks.md)
5. [Rollout and metrics](memo/05-rollout.md)

Behind the memo:

- [Field notes](evidence/field-notes.md): four cases from building Ophir: ideas that passed the
  checks of the time, or would have under a weaker gate, and the tests that caught them.
- [The validation gate, generalized](pseudocode/validation-gate.md): Part 1 is what Ophir does
  today within one study; Part 2 is the cross-study ledger it does not have.
- [The demo](demo/forking_paths.py) and its [tests](demo/test_forking_paths.py).

## Run the demo

Needs Python 3.10+ and `git` on your PATH. Synthetic data only; it runs in seconds. From the repo
root:

```bash
pip install -r demo/requirements.txt
cd demo
python forking_paths.py
```

The same commands work in PowerShell on Windows and in a macOS or Linux terminal. On macOS or
Linux, use `pip3` and `python3` if `python` isn't Python 3. Try `--trials 1000` or `--seed 7`
to see the same collapse with other searches, and `python -m pytest -q` to run the tests.

## License

The demo code in [`demo/`](demo/) is MIT licensed; see [`LICENSE`](LICENSE). Everything else (the
README, memo, field notes, pseudocode and mockups) is © 2026 Mitch Lipayon, all rights reserved.
