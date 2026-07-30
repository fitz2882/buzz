# Oracle Forecaster for Buzz

This directory is a complete, local-first operating package for a nightly AI
forecasting team in Buzz. It is designed around one canonical writer, bounded
evidence windows, deterministic statistics, and scored forecasts.

## Architecture

| Role | Default model | Effort | Buzz behavior |
|---|---|---:|---|
| Oracle Lead | `gpt-5.6-sol` | high | owner-only, parallelism 1 |
| Signal Scout | `gpt-5.6-terra` | medium | Lead allowlist, parallelism 1 |
| Evidence Skeptic | `sonnet` | provider default | Lead allowlist, parallelism 1 |
| Statistics | `scripts/oracle_stats.py` | deterministic | no model |

`gpt-5.6-terra` is the deployment-safe Scout default. `gpt-5.6-luna` is also
available in the current Buzz installation, but should replace Terra only after
a measured extraction-quality, latency, and cost comparison. The Claude Code
adapter exposes `sonnet` but no separate reasoning-effort control, so the
Skeptic uses the provider default.

## Persistent root

The canonical root is this directory:

`/Users/fitzy/Developer/buzz/examples/oracle-forecaster`

Oracle Lead is the only agent allowed to mutate files under
`RESEARCH/ORACLE/`, except that workers may write inside the active
`RESEARCH/ORACLE/RUNS/{run_id}/` directory.

## Buzz objects to create

1. Create a private stream named `oracle-ops`.
2. Create dedicated agents using the prompts under `agents/`.
3. Add all three agents and David to `oracle-ops`.
4. Open a direct message between David and Oracle Lead.
5. Set all three agents to parallelism 1.
6. Set Oracle Lead to owner-only responses.
7. Set Scout and Skeptic to allowlist responses, allowing Oracle Lead only.
8. Create the preparation workflow in `oracle-ops`.
9. Create the publication workflow in the David/Oracle Lead DM.

Workflow cron is UTC. Use the EDT files while Toronto is UTC−4 and the EST
files while Toronto is UTC−5.

## Deterministic statistics

Validate all persistent data:

```bash
python3 scripts/oracle_stats.py validate
```

Recompute `RESEARCH/ORACLE/METRICS.json` atomically:

```bash
python3 scripts/oracle_stats.py compute
```

The script uses only Python's standard library. It computes irregular-time
EWMAs at 14-, 90-, and 365-day half-lives, robust surprise, Brier scores,
baselines, and calibration bins. It never manufactures missing observations.

## Delivery semantics

The Oracle workflows use `send_message` because they are created inside the
exact operations channel and DM where the trigger belongs. Buzz's repaired
`send_dm` action is available for workflows that must address a pubkey directly;
it creates or reuses the native private DM channel and resurfaces hidden DMs.

Run `workflows/send-dm-smoke.yaml` after substituting a real recipient pubkey to
verify a deployed relay contains the native DM fix.
