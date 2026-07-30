#!/usr/bin/env python3
"""Validate Oracle ledgers and compute deterministic forecasting statistics."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import statistics
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


SCHEMA_VERSION = 1
HALF_LIVES_DAYS = {"fast": 14.0, "medium": 90.0, "structural": 365.0}
MINIMUM_SKILL_SAMPLE = 30
SERIES_COLUMNS = [
    "series_id",
    "observed_at_utc",
    "value",
    "unit",
    "entity",
    "metric_name",
    "benchmark_version",
    "evaluation_setting",
    "hardware",
    "source_event_id",
    "quality_weight",
    "is_revision",
    "revision_of",
]


class ValidationError(ValueError):
    """Raised when a persistent Oracle ledger violates its contract."""


def parse_timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} must be a non-empty ISO-8601 timestamp")
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValidationError(f"{field} is not a valid ISO-8601 timestamp: {value}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValidationError(f"{field} must include a timezone: {value}")
    return parsed.astimezone(timezone.utc)


def require_number(value: Any, field: str, minimum: float | None = None, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise ValidationError(f"{field} must be a finite number")
    result = float(value)
    if minimum is not None and result < minimum:
        raise ValidationError(f"{field} must be >= {minimum}")
    if maximum is not None and result > maximum:
        raise ValidationError(f"{field} must be <= {maximum}")
    return result


def require_string(record: dict[str, Any], field: str, context: str) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{context}.{field} must be a non-empty string")
    return value.strip()


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.exists():
        raise ValidationError(f"missing required ledger: {path}")
    with path.open(encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            if not raw_line.strip():
                continue
            try:
                row = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                raise ValidationError(f"{path.name}:{line_number}: invalid JSON: {exc.msg}") from exc
            if not isinstance(row, dict):
                raise ValidationError(f"{path.name}:{line_number}: each row must be a JSON object")
            rows.append(row)
    return rows


def ensure_unique(rows: Iterable[dict[str, Any]], id_field: str, ledger: str) -> set[str]:
    seen: set[str] = set()
    for index, row in enumerate(rows, start=1):
        identifier = require_string(row, id_field, f"{ledger}[{index}]")
        if identifier in seen:
            raise ValidationError(f"{ledger}: duplicate {id_field} {identifier}")
        seen.add(identifier)
    return seen


def validate_events(rows: list[dict[str, Any]]) -> set[str]:
    ids = ensure_unique(rows, "event_id", "EVENTS.jsonl")
    valid_types = {"research", "model", "compute", "product", "deployment", "policy", "market"}
    valid_statuses = {"verified", "partially_verified", "unverified", "disputed"}
    for index, row in enumerate(rows, start=1):
        context = f"EVENTS.jsonl[{index}]"
        for field in ("observed_at_utc", "published_at_utc", "discovered_at_utc"):
            parse_timestamp(row.get(field), f"{context}.{field}")
        if row.get("effective_at_utc") is not None:
            parse_timestamp(row.get("effective_at_utc"), f"{context}.effective_at_utc")
        require_string(row, "title", context)
        require_string(row, "claim", context)
        if row.get("event_type") not in valid_types:
            raise ValidationError(f"{context}.event_type must be one of {sorted(valid_types)}")
        if row.get("verification_status") not in valid_statuses:
            raise ValidationError(f"{context}.verification_status must be one of {sorted(valid_statuses)}")
        for field in ("confidence", "novelty", "impact", "surprise"):
            require_number(row.get(field), f"{context}.{field}", 0.0, 1.0)
        for field in ("entities", "source_urls", "source_family_ids", "dimensions", "comparable_series_ids", "counterevidence"):
            if not isinstance(row.get(field), list):
                raise ValidationError(f"{context}.{field} must be a list")
        if not isinstance(row.get("primary_source"), bool):
            raise ValidationError(f"{context}.primary_source must be boolean")
        if row["verification_status"] == "verified" and not row["source_urls"]:
            raise ValidationError(f"{context}: a verified event must include a source URL")
    return ids


def validate_forecasts(rows: list[dict[str, Any]]) -> set[str]:
    ids = ensure_unique(rows, "forecast_id", "FORECASTS.jsonl")
    valid_types = {"binary", "numeric", "scenario"}
    for index, row in enumerate(rows, start=1):
        context = f"FORECASTS.jsonl[{index}]"
        require_string(row, "question", context)
        forecast_type = row.get("forecast_type", row.get("type"))
        if forecast_type not in valid_types:
            raise ValidationError(f"{context}.forecast_type must be one of {sorted(valid_types)}")
        for field in ("created_at_utc", "evidence_cutoff_utc", "resolution_date_utc"):
            parse_timestamp(row.get(field), f"{context}.{field}")
        if forecast_type == "binary":
            require_number(row.get("probability"), f"{context}.probability", 0.0, 1.0)
            if row.get("base_rate") is not None:
                require_number(row.get("base_rate"), f"{context}.base_rate", 0.0, 1.0)
        supersedes = row.get("supersedes")
        if supersedes is not None and (not isinstance(supersedes, str) or not supersedes.strip()):
            raise ValidationError(f"{context}.supersedes must be null or a forecast ID")
    for index, row in enumerate(rows, start=1):
        supersedes = row.get("supersedes")
        if supersedes is not None and supersedes not in ids:
            raise ValidationError(f"FORECASTS.jsonl[{index}].supersedes references unknown forecast {supersedes}")
    return ids


def normalize_outcome(value: Any, field: str) -> float:
    if isinstance(value, bool):
        return float(value)
    return require_number(value, field, 0.0, 1.0)


def validate_resolutions(rows: list[dict[str, Any]], forecast_ids: set[str]) -> set[str]:
    ids = ensure_unique(rows, "resolution_id", "RESOLUTIONS.jsonl")
    valid_statuses = {"resolved", "invalid", "pending"}
    for index, row in enumerate(rows, start=1):
        context = f"RESOLUTIONS.jsonl[{index}]"
        forecast_id = require_string(row, "forecast_id", context)
        if forecast_id not in forecast_ids:
            raise ValidationError(f"{context}.forecast_id references unknown forecast {forecast_id}")
        status = row.get("status")
        if status not in valid_statuses:
            raise ValidationError(f"{context}.status must be one of {sorted(valid_statuses)}")
        parse_timestamp(row.get("resolved_at_utc"), f"{context}.resolved_at_utc")
        if status == "resolved":
            normalize_outcome(row.get("outcome"), f"{context}.outcome")
    return ids


def load_and_validate_series(path: Path, event_ids: set[str]) -> list[dict[str, Any]]:
    if not path.exists():
        raise ValidationError(f"missing required series file: {path}")
    rows: list[dict[str, Any]] = []
    seen_observations: set[tuple[str, str, bool]] = set()
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != SERIES_COLUMNS:
            raise ValidationError(f"SERIES.csv columns must exactly equal {','.join(SERIES_COLUMNS)}")
        for index, raw in enumerate(reader, start=2):
            context = f"SERIES.csv:{index}"
            series_id = raw["series_id"].strip()
            if not series_id:
                raise ValidationError(f"{context}.series_id must be non-empty")
            observed_at = parse_timestamp(raw["observed_at_utc"], f"{context}.observed_at_utc")
            value = require_number_from_text(raw["value"], f"{context}.value")
            quality_weight = require_number_from_text(raw["quality_weight"], f"{context}.quality_weight", 0.0, 1.0)
            is_revision = parse_bool(raw["is_revision"], f"{context}.is_revision")
            source_event_id = raw["source_event_id"].strip()
            if source_event_id not in event_ids:
                raise ValidationError(f"{context}.source_event_id references unknown event {source_event_id}")
            key = (series_id, observed_at.isoformat(), is_revision)
            if key in seen_observations:
                raise ValidationError(f"{context}: duplicate series observation {series_id} at {observed_at.isoformat()}")
            seen_observations.add(key)
            revision_of = raw["revision_of"].strip()
            if is_revision and not revision_of:
                raise ValidationError(f"{context}.revision_of is required when is_revision is true")
            if not is_revision and revision_of:
                raise ValidationError(f"{context}.revision_of must be empty when is_revision is false")
            rows.append({**raw, "observed_at": observed_at, "value_number": value, "quality_weight_number": quality_weight, "is_revision_bool": is_revision})
    return rows


def require_number_from_text(value: str, field: str, minimum: float | None = None, maximum: float | None = None) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be a finite number") from exc
    return require_number(parsed, field, minimum, maximum)


def parse_bool(value: str, field: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes"}:
        return True
    if normalized in {"false", "0", "no"}:
        return False
    raise ValidationError(f"{field} must be true or false")


def validate_root(root: Path) -> dict[str, Any]:
    data_root = root / "RESEARCH" / "ORACLE"
    events = load_jsonl(data_root / "EVENTS.jsonl")
    forecasts = load_jsonl(data_root / "FORECASTS.jsonl")
    resolutions = load_jsonl(data_root / "RESOLUTIONS.jsonl")
    event_ids = validate_events(events)
    forecast_ids = validate_forecasts(forecasts)
    validate_resolutions(resolutions, forecast_ids)
    series = load_and_validate_series(data_root / "SERIES.csv", event_ids)
    return {"events": events, "forecasts": forecasts, "resolutions": resolutions, "series": series}


def irregular_ewma(observations: list[tuple[datetime, float]], half_life_days: float) -> float | None:
    if not observations:
        return None
    ordered = sorted(observations, key=lambda item: item[0])
    result = ordered[0][1]
    previous_time = ordered[0][0]
    for observed_at, value in ordered[1:]:
        elapsed_days = max((observed_at - previous_time).total_seconds() / 86400.0, 0.0)
        decay = math.exp(-math.log(2.0) * elapsed_days / half_life_days)
        result = decay * result + (1.0 - decay) * value
        previous_time = observed_at
    return result


def robust_surprise(values: list[float]) -> float | None:
    if len(values) < 3:
        return None
    history = values[:-1]
    center = statistics.median(history)
    deviations = [abs(value - center) for value in history]
    mad = statistics.median(deviations)
    observed_scale = max(max(history) - min(history), abs(center), 1.0)
    scale_floor = observed_scale * 1e-9
    robust_sigma = max(1.4826 * mad, scale_floor)
    return (values[-1] - center) / robust_sigma


def compute_series_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["series_id"]].append(row)
    output: dict[str, Any] = {}
    for series_id, observations in sorted(grouped.items()):
        observations.sort(key=lambda row: row["observed_at"])
        points = [(row["observed_at"], row["value_number"]) for row in observations]
        values = [value for _, value in points]
        ewm = {name: irregular_ewma(points, half_life) for name, half_life in HALF_LIVES_DAYS.items()}
        latest = observations[-1]
        output[series_id] = {
            "observation_count": len(observations),
            "latest_observed_at_utc": latest["observed_at"].isoformat().replace("+00:00", "Z"),
            "latest_value": latest["value_number"],
            "unit": latest["unit"],
            "quality_weight": latest["quality_weight_number"],
            "ewma": ewm,
            "fast_minus_medium": none_safe_difference(ewm["fast"], ewm["medium"]),
            "medium_minus_structural": none_safe_difference(ewm["medium"], ewm["structural"]),
            "robust_surprise_z": robust_surprise(values),
        }
    return output


def none_safe_difference(left: float | None, right: float | None) -> float | None:
    if left is None or right is None:
        return None
    return left - right


def compute_forecast_metrics(forecasts: list[dict[str, Any]], resolutions: list[dict[str, Any]]) -> dict[str, Any]:
    forecast_by_id = {row["forecast_id"]: row for row in forecasts}
    latest_resolution: dict[str, dict[str, Any]] = {}
    for row in resolutions:
        if row.get("status") != "resolved":
            continue
        forecast_id = row["forecast_id"]
        existing = latest_resolution.get(forecast_id)
        if existing is None or parse_timestamp(row["resolved_at_utc"], "resolved_at_utc") > parse_timestamp(existing["resolved_at_utc"], "resolved_at_utc"):
            latest_resolution[forecast_id] = row

    scored: list[dict[str, float]] = []
    for forecast_id, resolution in latest_resolution.items():
        forecast = forecast_by_id[forecast_id]
        if forecast.get("forecast_type", forecast.get("type")) != "binary":
            continue
        probability = float(forecast["probability"])
        outcome = normalize_outcome(resolution["outcome"], f"resolution for {forecast_id}")
        item = {"probability": probability, "outcome": outcome, "brier": (probability - outcome) ** 2}
        if forecast.get("base_rate") is not None:
            base_rate = float(forecast["base_rate"])
            item["base_rate_brier"] = (base_rate - outcome) ** 2
        scored.append(item)

    calibration = []
    for lower_tenth in range(10):
        lower = lower_tenth / 10.0
        upper = (lower_tenth + 1) / 10.0
        bucket = [item for item in scored if item["probability"] >= lower and (item["probability"] < upper or (lower_tenth == 9 and item["probability"] <= upper))]
        if bucket:
            calibration.append({
                "probability_band": f"{lower:.1f}-{upper:.1f}",
                "count": len(bucket),
                "mean_forecast_probability": statistics.fmean(item["probability"] for item in bucket),
                "observed_frequency": statistics.fmean(item["outcome"] for item in bucket),
                "mean_brier": statistics.fmean(item["brier"] for item in bucket),
            })

    declared_base_items = [item for item in scored if "base_rate_brier" in item]
    mean_brier = statistics.fmean(item["brier"] for item in scored) if scored else None
    uninformed_brier = statistics.fmean((0.5 - item["outcome"]) ** 2 for item in scored) if scored else None
    declared_base_brier = statistics.fmean(item["base_rate_brier"] for item in declared_base_items) if declared_base_items else None
    eligible = (
        len(scored) >= MINIMUM_SKILL_SAMPLE
        and mean_brier is not None
        and uninformed_brier is not None
        and mean_brier < uninformed_brier
        and (declared_base_brier is None or mean_brier < declared_base_brier)
    )
    if len(scored) < MINIMUM_SKILL_SAMPLE:
        reason = f"Only {len(scored)} resolved binary forecasts; {MINIMUM_SKILL_SAMPLE} are required."
    elif mean_brier is not None and uninformed_brier is not None and mean_brier >= uninformed_brier:
        reason = "Mean Brier score does not beat the uninformed 0.5 baseline."
    elif declared_base_brier is not None and mean_brier is not None and mean_brier >= declared_base_brier:
        reason = "Mean Brier score does not beat the forecasts' declared base-rate baseline."
    elif declared_base_brier is None:
        reason = "Eligible against the uninformed baseline; no declared base-rate observations are available."
    else:
        reason = "Minimum sample reached and mean Brier score beats all available declared baselines."

    return {
        "resolved_count": len(scored),
        "mean_brier": mean_brier,
        "uninformed_0_5_mean_brier": uninformed_brier,
        "declared_base_rate_sample_count": len(declared_base_items),
        "declared_base_rate_mean_brier": declared_base_brier,
        "calibration": calibration,
        "skill_claim": {"eligible": eligible, "minimum_resolved_binary_forecasts": MINIMUM_SKILL_SAMPLE, "reason": reason},
    }


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, path)
    except BaseException:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def compute(root: Path) -> dict[str, Any]:
    data = validate_root(root)
    series_metrics = compute_series_metrics(data["series"])
    forecast = compute_forecast_metrics(data["forecasts"], data["resolutions"])
    payload = {
        "schema_version": SCHEMA_VERSION,
        "computed_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "data_health": {
            "events": len(data["events"]),
            "verified_events": sum(row["verification_status"] == "verified" for row in data["events"]),
            "series": len(series_metrics),
            "observations": len(data["series"]),
            "forecasts": len(data["forecasts"]),
            "resolved_binary_forecasts": forecast["resolved_count"],
        },
        "series_metrics": series_metrics,
        "forecast_metrics": {key: value for key, value in forecast.items() if key != "skill_claim"},
        "skill_claim": forecast["skill_claim"],
    }
    atomic_write_json(root / "RESEARCH" / "ORACLE" / "METRICS.json", payload)
    return payload


def default_root() -> Path:
    return Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "compute"))
    parser.add_argument("--root", type=Path, default=default_root(), help="Oracle package root")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        data = validate_root(root) if args.command == "validate" else compute(root)
    except ValidationError as exc:
        print(f"invalid: {exc}")
        return 1
    if args.command == "validate":
        print(
            "valid: "
            f"{len(data['events'])} events, {len(data['series'])} observations, "
            f"{len(data['forecasts'])} forecasts, {len(data['resolutions'])} resolutions"
        )
    else:
        print(f"computed: {root / 'RESEARCH' / 'ORACLE' / 'METRICS.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
