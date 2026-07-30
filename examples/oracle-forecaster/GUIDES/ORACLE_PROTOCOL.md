# Oracle Protocol

## 1. Objective

Oracle turns bounded AI evidence into auditable forecasts and evidence-derived
business opportunities. It does not claim prophetic ability. Predictive skill
must be demonstrated by preregistered, resolved forecasts that outperform
declared baselines over a meaningful sample.

## 2. Invariants

- Oracle Lead is the only canonical writer and the only final publisher.
- Worker agents write only under the current run directory.
- Evidence, forecasts, resolutions, and method changes are append-only.
- Every run locks a UTC evidence cutoff before collection.
- Information published after a forecast cutoff cannot affect its score.
- Statistics are executed by `scripts/oracle_stats.py`, not estimated by an LLM.
- Facts, interpretations, forecasts, scenarios, and sensory narrative remain
  explicitly separated.
- Missing evidence, failed browsing, failed computation, and missing workers are
  disclosed rather than silently replaced with model memory.

## 3. Run state machine

`created → collecting → verifying → analyzing → drafting → ready_to_publish → published`

Any stage may transition to `failed`. A repeated PREPARE resumes an existing
nonterminal run with the same run ID. A repeated PUBLISH is a no-op if the run
already records a successful publication event ID.

`STATE.json` records:

- active run ID and status;
- previous successful cutoff;
- preparation cutoff and publication deadline;
- publication cutoff after the final sweep;
- team mode and actual model receipt;
- canonical writer lock;
- last published Buzz event ID;
- structured failure, if any.

The successful cutoff advances only after both the final Buzz message and all
required canonical writes succeed.

## 4. Team protocol

### Oracle Lead

Owns state, delegates one stage at a time, freezes verified evidence, executes
the deterministic analysis, issues forecasts, prepares the report, and publishes
to David. It must never let workers mutate canonical ledgers.

### Signal Scout

Reads the source registry, searches the bounded window, and writes only:

`RESEARCH/ORACLE/RUNS/{run_id}/candidate_events.jsonl`

It records publication time, discovery time, URLs, evidence-family IDs, atomic
claims, comparable-series candidates, and limitations. Social posts are leads,
not confirmation.

### Evidence Skeptic

Reads the candidate file and writes only:

`RESEARCH/ORACLE/RUNS/{run_id}/verification.jsonl`

It checks source independence, primary-source support, benchmark comparability,
novelty, counterevidence, and whether a claimed breakthrough occurred inside the
window. It may reject records; it may not rewrite the candidate file.

### Single-agent fallback

If a worker, channel, or model is unavailable, Oracle Lead executes the same
stages sequentially, records `team_mode: false`, and discloses that independent
verification did not occur.

## 5. Evidence window

The primary nightly window begins immediately after the previous successful
publication cutoff and ends at the current publication cutoff. PREPARE freezes a
provisional cutoff; PUBLISH performs one final bounded sweep.

Older evidence discovered during the run is retained with its real publication
time and reported separately. It is never labeled a last-24-hours breakthrough.
On first run, use a clearly labeled bounded bootstrap window.

## 6. Source hierarchy

1. Primary: paper, repository, model card, raw benchmark, official pricing,
   regulatory filing, or documented deployment.
2. Independent: credible reproduction, third-party deployment data, or regulator
   record.
3. Informed secondary: technical reporting with named upstream evidence.
4. Discovery only: social post, anonymous claim, or aggregator.

Several URLs repeating one announcement are one evidence family. Company claims
remain claims until reproduced or supported by hard deployment data.

## 7. Event ledger

Every `EVENTS.jsonl` row contains:

```json
{
  "event_id": "evt_YYYYMMDD_slug",
  "observed_at_utc": "ISO-8601 timestamp",
  "published_at_utc": "ISO-8601 timestamp",
  "effective_at_utc": null,
  "discovered_at_utc": "ISO-8601 timestamp",
  "title": "short factual label",
  "event_type": "research|model|compute|product|deployment|policy|market",
  "entities": [],
  "claim": "one atomic claim",
  "source_urls": [],
  "source_family_ids": [],
  "primary_source": false,
  "verification_status": "verified|partially_verified|unverified|disputed",
  "confidence": 0.0,
  "novelty": 0.0,
  "impact": 0.0,
  "surprise": 0.0,
  "dimensions": [],
  "comparable_series_ids": [],
  "counterevidence": [],
  "notes": ""
}
```

IDs are unique and immutable. Corrections append a new record referencing the
superseded ID in `notes`.

## 8. Comparable time series

`SERIES.csv` columns are:

`series_id,observed_at_utc,value,unit,entity,metric_name,benchmark_version,evaluation_setting,hardware,source_event_id,quality_weight,is_revision,revision_of`

A series ID represents one stable measurement definition. A benchmark version,
evaluation protocol, hardware regime, or model-class change starts a new series
unless an explicitly documented bridge exists. Missing days are not zeros.

For elapsed time `Δt` and half-life `h`:

`lambda = exp(-ln(2) * Δt / h)`

`EWMA_t = lambda * EWMA_previous + (1 - lambda) * observation_t`

Default half-lives are 14 days (fast), 90 days (medium), and 365 days
(structural). `oracle_stats.py` also reports fast-minus-medium,
medium-minus-structural, and a median-absolute-deviation robust surprise.

## 9. Regime changes

A possible regime change requires a preregistered combination of:

- a large robust surprise;
- material fast/medium divergence;
- corroboration across two independent evidence families or two distinct
  comparable dimensions; and
- persistence or a confirming independent observation, unless a singular event
  directly changes a physical or legal constraint.

Record the effective date, fired tests, probability, affected forecasts,
counterevidence, and invalidation condition. Never erase the prior regime.

## 10. Forecast ledger

Every forecast must define an unambiguous question, type, probability or numeric
interval, evidence cutoff, horizon, resolution date, resolution criteria,
acceptable sources, base rate, drivers, counterevidence, and invalidation
triggers. Revisions append a new forecast and reference `supersedes`; the
original remains unchanged.

Horizon discipline:

- 0–30 days: specific resolvable predictions.
- 1–12 months: probabilistic predictions with measurable outcomes.
- 1–3 years: conditional forecasts tied to leading indicators.
- 3–10 years: scenario ranges.
- Beyond 10 years: explicitly speculative scenarios.

Confidence and specificity decline as the horizon expands.

## 11. Resolution and scoring

Binary forecasts use Brier score `(p - y)^2`. Report mean Brier overall and by
horizon, domain, probability band, and method version. Compare against:

- uninformed 50% probability;
- the forecast's declared historical base rate; and
- simple trend persistence where the question supports it.

Ambiguous or materially changed questions become `invalid`, not convenient wins
or losses. Do not claim demonstrated advantage before at least 30 resolved binary
forecasts, and always report sample size and uncertainty.

## 12. Business opportunities

An opportunity must trace to verified evidence and at least one explicit
twelve-month forecast. It must identify the unmet need, buyer, budget owner,
urgency trigger, incumbent blind spot, probability, market window, smallest
useful wedge, owner advantage, distribution path, dependencies, seven-day
experiment, and measurable kill criterion.

If none clears the threshold, write exactly:

`No new opportunity met the evidence threshold tonight.`

## 13. Continual improvement

Write the hypothesis, target metric, evaluation window, and expected failure
mode to `METHOD_CHANGELOG.md` before changing a method. Compare old and proposed
methods walk-forward using information available at each historical cutoff.
Apply accepted changes prospectively and version every parameter.

## 14. Nightly report contract

1. Cutoff and data-health statement.
2. Verified breakthroughs since the previous cutoff.
3. Older events discovered tonight, separately labeled.
4. Trend and possible regime-change update.
5. New or revised forecasts and probability changes.
6. Forecasts resolved tonight and updated accuracy.
7. Multi-horizon outlook.
8. Clearly labeled sensory scenario vignette.
9. Qualified twelve-month business opportunities.
10. Unknowns, counterevidence, and watched indicators.
11. Team/model receipt identifying stages that actually ran.
12. Persistence receipt identifying successfully updated files and Buzz event ID.

Sensory description is a scenario tool, not evidence. Touch, smell, and taste are
included only when a credible robotics, environment, food, medicine,
manufacturing, or consumer-product mechanism exists.

