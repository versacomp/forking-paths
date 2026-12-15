# Validation receipt: mockup

An illustrative mockup of what a published methodology's page could show. The methodology is the
demo's pure-noise winner (see [`../demo/sample-output.txt`](../demo/sample-output.txt)); it is a
made-up example, not a real methodology or a real Tilt page. Field names and wording follow
[3. The product](../memo/03-product.md). A drawn version is in
[`validation-receipt.svg`](validation-receipt.svg).

![Validation receipt mockup](validation-receipt.svg)

## Methodology page header (illustrative)

```
Methodology page -- illustrative
----------------------------------------------------------------
Example Methodology (trial_0016)            Published version 1
```

## Listing card badge

```
Not distinguishable from luck · 200 trials observed
```

## Validation receipt

```
================================================================
  VALIDATION RECEIPT                         published version 1
================================================================

  Headline metric
    Sharpe (annual) .................... 1.47
    PSR, 1 trial reported .............. 0.999   [PASS]

  Corrected metric
    Deflated Sharpe (DSR) .............. 0.680   [FAIL]
    Verdict ............................ not distinguishable from luck

  Observed trials / effective trials
    Trials observed in history ......... 200
    Effective independent trials ....... 200

  Ledger completeness
    Full: 200 of 200 trials recorded natively, 0 imported

  Held-out result
    Pending: fills in after publishing

  Validation methods applied
    Deflation .......................... applied
    Both-blocks ........................ pending (needs the held-out period)

  Publish sign-off
    Approved by a person, with this receipt in front of them

----------------------------------------------------------------
  Illustrative example. Every strategy in the demo is pure noise.
================================================================
```

## Notes on the values

- Best trial, headline Sharpe, PSR, trials observed, DSR and verdict come straight from
  `demo/sample-output.txt`.
- Effective independent trials is 200 because the demo's 200 trials are independent noise, so
  clustering removes nothing.
- Ledger completeness is full because the example history is native, not imported.
- The held-out result is pending by design: at launch, the held-out period is the record after
  publishing.
