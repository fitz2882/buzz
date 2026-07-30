# Oracle Nightly Report — 2026-07-29

## 1. Cutoff and data-health statement

**Evidence window:** after the previous successful publication cutoff, **2026-07-28 06:28:47 UTC**, through the final publication cutoff, **2026-07-29 03:00:00 UTC**. PREPARE locked a provisional cutoff at **02:31:20 UTC**; PUBLISH then checked the remaining 28 minutes 40 seconds.

The final sweep checked current official OpenAI, Anthropic, Google DeepMind, Microsoft/NVIDIA, and U.S. Department of Energy surfaces. It found no material item with a publication time that could be verified inside the post-PREPARE interval. Search results that exposed only a calendar date, an event date, or an undated crawl state were not admitted. Canonical evidence therefore did not change after PREPARE.

One candidate was collected and accepted as a narrow, dated corporate testing announcement. It is not a verified breakthrough and supplies no comparable-series observation. Canonical health after deterministic computation: **6 events, 4 forecasts, 0 series observations, and 0 resolutions**. Five events are marked verified and one partially verified.

`python3 scripts/oracle_stats.py compute` exited 0. `python3 scripts/oracle_stats.py validate` reported `valid: 6 events, 0 observations, 4 forecasts, 0 resolutions`. The full statistics test suite also passed: 5 tests.

Oracle still has **no demonstrated forecasting skill**: 0 resolved binary forecasts versus the protocol's 30-resolution minimum.

## 2. Verified breakthroughs since the previous cutoff

**No new capability or scientific breakthrough met the verification threshold.**

SonicWall announced on July 28 that it is participating in Anthropic's Project Glasswing and testing Claude Mythos 5 for vulnerability discovery and code review across SonicWall software. The same-announcement PR Newswire distribution is timestamped July 28 at 08:00 ET, placing it inside the locked window. This verifies the announcement and its timing, not the deployment outcome. SonicWall disclosed no vulnerability count, true-positive rate, remediation time, external audit, or measured security improvement. [SonicWall, July 28, 2026](https://www.sonicwall.com/it-it/news/sonicwall-joins-anthropic-s-project-glasswing) · [PR Newswire, July 28, 2026](https://www.prnewswire.com/news-releases/sonicwall-joins-anthropics-project-glasswing-302836009.html)

Anthropic's June release establishes that Mythos 5 is an upgrade to Mythos Preview, resolving the version-name ambiguity in the Scout candidate. It does not independently confirm SonicWall's outcomes. [Anthropic, June 9, 2026](https://www.anthropic.com/news/claude-fable-5-mythos-5)

## 3. Older events discovered tonight

No older event was accepted into the canonical ledger tonight. Older Project Glasswing material was used only to check model identity and context; it was not relabeled as new evidence.

## 4. Trend and possible regime-change update

No quantitative trend can be computed because `SERIES.csv` still has zero observations; the 14-, 90-, and 365-day EWMAs, divergence measures, and robust surprise remain undefined.

The SonicWall announcement is consistent with a directional spread of limited-access defensive AI into critical-software vendors, but it is one participant's statement inside an existing program. It does not create a new independent capability family, persistence test, or comparable dimension.

The previously reported **possible evaluation-containment regime shift remains at 60%**, unchanged. The new evidence does not fire an additional preregistered test. Counterevidence remains that recent signals may reflect unusual gated configurations and company-selected deployments rather than a general change in reliable capability.

## 5. New or revised forecasts and probability changes

No new forecast or probability revision is justified tonight. The four outstanding forecasts remain exactly as issued:

| Forecast | Probability | Resolution |
|---|---:|---|
| Substantive OpenAI or Hugging Face technical follow-up on the July incident | 70% | 2026-08-28 |
| Named Presence partner confirms external-customer production plus a quantified outcome | 55% | 2027-01-01 |
| Genesis Mission publishes a measured operational or scientific result | 72% | 2027-07-28 |
| Two major providers offer one GA enterprise-agent product with policy, evaluation, escalation, and outcome telemetry | 78% | 2027-07-28 |

The SonicWall announcement is not evidence for any of those success criteria and therefore does not move their probabilities.

## 6. Forecasts resolved tonight and updated accuracy

No forecast reached its resolution date or met an early unambiguous resolution condition. Mean Brier score, calibration, and comparisons with the 0.50 and declared-base-rate baselines remain undefined. Resolved binary sample: **0**.

## 7. Multi-horizon outlook

- **0–30 days:** The highest-information event remains a substantive technical follow-up on the July evaluation-linked intrusion; probability unchanged at 70%.
- **1–12 months:** Gated cyber models may spread to more named critical-software participants, but the decisive evidence will be independently checked vulnerabilities, remediation throughput, and production-security outcomes—not participation announcements.
- **1–3 years, conditional:** If multiple vendors publish comparable validation and patching metrics, AI-assisted vulnerability discovery could shift the bottleneck from finding flaws to verification, disclosure coordination, and safe patch deployment.
- **3–10 years, scenario range:** Continuous machine-assisted security review could become infrastructure, but false positives, exploit dual use, software liability, embargo handling, and human verification may remain the binding constraints.

## 8. Scenario vignette

**Scenario vignette — not evidence; conditional on measured defensive deployments becoming repeatable.**

A release candidate enters a sealed security queue overnight. By morning, an agent has proposed a small set of exploit traces and patches, each linked to a reproducible test. The security lead does not trust the prose; she trusts the replay. One finding is rejected as environmental noise, one patch is held for disclosure coordination, and one is merged after the same exploit fails against the repaired build. The practical change is not autonomous security. It is a much faster, inspectable handoff between discovery and human-controlled remediation.

## 9. What is possible today that wasn't possible 3 years ago?

**Newly practical, not proven impossible in 2023:** a limited-access frontier model can now be trialed inside a critical-software vendor's own vulnerability-discovery and code-review workflow. SonicWall's July 28 announcement is current first-party testing evidence; Anthropic documents Mythos 5 as a gated upgrade used through Project Glasswing. Availability is **company-claimed limited-access deployment**, not general availability. [SonicWall, July 28, 2026](https://www.sonicwall.com/it-it/news/sonicwall-joins-anthropic-s-project-glasswing) · [Anthropic, June 9, 2026](https://www.anthropic.com/news/claude-fable-5-mythos-5)

- **Previously binding constraint:** insufficiently reliable long-context code reasoning, exploit-oriented tool use, safe access controls, and operational confidence for vendors to use a frontier model directly on sensitive proprietary code.
- **Enabling change:** stronger coding and cyber capability combined with gated distribution to vetted defenders and program-level operational support.
- **What it enables now:** continuous pre-release scanning and agent-assisted review can be trialed inside the software owner, with findings routed into existing verification and remediation workflows.
- **Evidence limit:** tonight's preparation did not verify a matched July 29, 2023 benchmark or deployment baseline. The three-year comparison is therefore **uncertain**. The defensible claim is a change in practicality and access, not that AI-assisted vulnerability work was literally impossible three years ago.

## 10. Qualified twelve-month business opportunities, including novelty analysis and closest analogs

### Rejected lead: vendor-neutral disclosure-grade vulnerability verification queue

- **Evidence and twelve-month forecast link:** the lead depends on defensive-model deployments spreading and on the outstanding 78% enterprise-controls forecast, but that forecast does not directly resolve cyber triage demand.
- **Unmet need:** convert high-volume model findings into reproducible evidence, owner routing, embargo-safe disclosure packets, and verified patches.
- **Buyer / budget owner:** AppSec or Product Security lead; budget owner would usually be the CISO or VP Engineering.
- **Urgency trigger:** a material rise in candidate vulnerabilities without matching human triage capacity.
- **Closest analogs and overlap:** GitHub Copilot Autofix already turns CodeQL alerts into proposed fixes and can run agentic remediation with validation; Anthropic's Project Glasswing supplies models and tooling for defensive discovery. [GitHub product documentation, accessed July 29, 2026](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning) · [Anthropic Project Glasswing](https://www.anthropic.com/project/glasswing)
- **Possible structural difference:** a vendor-neutral layer centered on cross-provider provenance, reproducibility, disclosure embargoes, and patch-verification receipts rather than detection or code generation.
- **Novelty confidence:** 35%. The bounded search was limited to the accepted evidence, Anthropic's official program material, and GitHub's official security-product documentation. It did not establish an uncrowded market.
- **Why it was less practical three years earlier:** the expected volume and quality of model-generated vulnerability findings were lower, weakening the need for a specialized coordination layer. The historical comparison remains uncertain without a matched 2023 baseline.
- **Incumbent blind spot:** provider-native tools may optimize their own alerts and fixes rather than neutral, cross-vendor disclosure evidence.
- **Probability / market window:** only 30% probability of securing a paid design partner within 12 months; possible window 6–18 months if verified finding volume rises.
- **Smallest useful wedge:** import SARIF plus exploit-reproduction artifacts and produce one disclosure packet with a replayable test, owner map, embargo state, and patch-verification receipt.
- **Owner advantage:** David's data lineage, agent workflow, and auditability experience fit the evidence layer; lack of an established security-buyer channel or disclosed vulnerability-handling credentials is a material weakness.
- **Distribution path:** direct interviews with product-security teams already processing agent-generated findings; no channel advantage is currently verified.
- **Dependencies:** access to sanitized real findings, coordinated-disclosure counsel or expertise, stable tool outputs, and at least one design partner.
- **Seven-day experiment:** interview five product-security leads and ask each to replay one sanitized finding through a paper prototype; do not build a scanner.
- **Kill criterion:** reject if fewer than 3 of 5 report a recurring triage/disclosure bottleneck, none will share a sanitized workflow, or two established products already provide provider-neutral reproducibility plus embargo and patch receipts.
- **What would falsify novelty:** finding two close products with the same cross-provider evidence, disclosure, and verification workflow. **What would show crowding:** multiple security platforms selling this exact wedge to the same budget owner.

The lead fails tonight's evidence and novelty thresholds because demand, buyer access, and structural differentiation are not verified.

No new opportunity met the evidence threshold tonight.

## 11. Unknowns, counterevidence, and watched indicators

**Unknowns:** whether SonicWall's testing is continuous or episodic; how many findings were generated; validation and false-positive rates; whether any finding reached remediation; whether testing affects shipped software; and whether independent auditors or customers can verify outcomes.

**Counterevidence:** the announcement may be participant marketing around a pre-existing gated program; no quantified result was released; the two July 28 pages are one corporate evidence family; established application-security platforms already automate alert remediation.

**Watch next:** SonicWall or Anthropic publishing a reproducible finding and patch; third-party validation; consistent metrics across multiple Glasswing participants; evidence of the verification/disclosure bottleneck; and production outcomes rather than participant counts.

## 12. Team/model receipt identifying stages that actually ran

- **Oracle Lead:** `gpt-5.6-sol` — locked the run, verified the fallback evidence, froze the set, mutated canonical ledgers, ran deterministic analysis, and prepared this draft.
- **Signal Scout:** `gpt-5.6-terra` — completed bounded collection; one candidate and `scout_receipt.json` were written.
- **Evidence Skeptic:** did not run. Its CLI authentication failed in Buzz event `0958d927f0b9b95a459f46f8e852457c6345bb7b85af920567268338db6f0641`.
- **Team mode:** `false`. Collection was delegated successfully, but independent verification was missing; Oracle Lead executed the documented sequential fallback.
- **Statistics:** deterministic compute and validation exited 0; the full 5-test suite passed.
- **Browsing:** Scout checked official provider surfaces. Oracle Lead directly verified SonicWall, PR Newswire, Anthropic, and the bounded GitHub analog material, then completed a final official-source sweep for **02:31:20–03:00:00 UTC**. No post-PREPARE item had both material content and a verifiable in-window publication time.

## 13. Persistence receipt identifying successfully updated files and Buzz event ID

Successfully updated during PREPARE:

- `RESEARCH/ORACLE/EVENTS.jsonl`
- `RESEARCH/ORACLE/METRICS.json`
- `RESEARCH/ORACLE/STATE.json`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/run_manifest.json`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/candidate_events.jsonl`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/scout_receipt.json`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/verification.jsonl`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/verification_fallback_receipt.json`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/frozen_verified_set.json`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/source_access.json`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/report_draft.md`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/preparation_receipt.json`

`FORECASTS.jsonl`, `RESOLUTIONS.jsonl`, and `SERIES.csv` were validated but unchanged.

Successfully written during PUBLISH before relay submission:

- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/final_source_sweep.json`
- `RESEARCH/ORACLE/RUNS/oracle_20260729T023120Z/report_final.md`

**Buzz publication event ID:** recorded immediately after relay acceptance in `STATE.json` and the run-scoped `publication_receipt.json`, then reported in a separate receipt message. An event cannot contain its own ID because the ID is derived from the already-signed content; this report body will not be edited after publication.
