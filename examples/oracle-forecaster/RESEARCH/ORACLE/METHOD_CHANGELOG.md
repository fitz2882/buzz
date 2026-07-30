# Oracle Method Changelog

Changes are prospective. Add the hypothesis, target metric, evaluation window,
expected failure mode, decision, and effective cutoff before applying a change.

## v1 — 2026-07-27

- Status: active initial method.
- Evidence: bounded event-time ledger with evidence-family deduplication.
- Trend state: irregular-time EWMAs with 14-, 90-, and 365-day half-lives.
- Surprise: latest residual divided by rolling MAD-based robust scale.
- Binary accuracy: Brier score versus 0.50 and declared base-rate baselines.
- Skill gate: at least 30 resolved binary forecasts; sample size and uncertainty
  remain mandatory after the gate.
- Reason: establish a transparent baseline before optimizing parameters.

