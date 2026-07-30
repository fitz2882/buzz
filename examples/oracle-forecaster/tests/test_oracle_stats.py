from __future__ import annotations

import csv
import importlib.util
import json
import math
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "oracle_stats.py"
SPEC = importlib.util.spec_from_file_location("oracle_stats", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
oracle_stats = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(oracle_stats)


class OracleStatsTests(unittest.TestCase):
    def test_irregular_ewma_uses_elapsed_time(self) -> None:
        points = [
            (datetime(2026, 1, 1, tzinfo=timezone.utc), 0.0),
            (datetime(2026, 1, 15, tzinfo=timezone.utc), 10.0),
        ]
        self.assertAlmostEqual(oracle_stats.irregular_ewma(points, 14.0), 5.0)

    def test_forecast_scoring_and_calibration(self) -> None:
        forecasts = [
            {"forecast_id": "a", "forecast_type": "binary", "probability": 0.8, "base_rate": 0.4},
            {"forecast_id": "b", "forecast_type": "binary", "probability": 0.2, "base_rate": 0.6},
        ]
        resolutions = [
            {"resolution_id": "ra", "forecast_id": "a", "status": "resolved", "outcome": True, "resolved_at_utc": "2026-02-01T00:00:00Z"},
            {"resolution_id": "rb", "forecast_id": "b", "status": "resolved", "outcome": False, "resolved_at_utc": "2026-02-01T00:00:00Z"},
        ]
        result = oracle_stats.compute_forecast_metrics(forecasts, resolutions)
        self.assertAlmostEqual(result["mean_brier"], 0.04)
        self.assertAlmostEqual(result["uninformed_0_5_mean_brier"], 0.25)
        self.assertAlmostEqual(result["declared_base_rate_mean_brier"], 0.36)
        self.assertEqual(sum(bucket["count"] for bucket in result["calibration"]), 2)
        self.assertFalse(result["skill_claim"]["eligible"])

    def test_duplicate_event_ids_are_rejected(self) -> None:
        row = self.event("evt_same")
        with self.assertRaisesRegex(oracle_stats.ValidationError, "duplicate event_id"):
            oracle_stats.validate_events([row, dict(row)])

    def test_probability_outside_unit_interval_is_rejected(self) -> None:
        forecast = self.forecast("forecast_bad")
        forecast["probability"] = 1.01
        with self.assertRaisesRegex(oracle_stats.ValidationError, "probability must be <= 1.0"):
            oracle_stats.validate_forecasts([forecast])

    def test_compute_end_to_end_writes_atomic_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            data_root = root / "RESEARCH" / "ORACLE"
            data_root.mkdir(parents=True)
            self.write_jsonl(data_root / "EVENTS.jsonl", [self.event("evt_1")])
            self.write_jsonl(data_root / "FORECASTS.jsonl", [self.forecast("fc_1")])
            self.write_jsonl(
                data_root / "RESOLUTIONS.jsonl",
                [{
                    "resolution_id": "res_1",
                    "forecast_id": "fc_1",
                    "status": "resolved",
                    "outcome": 1,
                    "resolved_at_utc": "2026-02-01T00:00:00Z",
                }],
            )
            with (data_root / "SERIES.csv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=oracle_stats.SERIES_COLUMNS)
                writer.writeheader()
                for day, value in ((1, 10), (15, 20), (29, 30)):
                    writer.writerow({
                        "series_id": "capability_index",
                        "observed_at_utc": f"2026-01-{day:02d}T00:00:00Z",
                        "value": value,
                        "unit": "index",
                        "entity": "test",
                        "metric_name": "capability",
                        "benchmark_version": "v1",
                        "evaluation_setting": "fixed",
                        "hardware": "fixed",
                        "source_event_id": "evt_1",
                        "quality_weight": 1,
                        "is_revision": "false",
                        "revision_of": "",
                    })
            result = oracle_stats.compute(root)
            stored = json.loads((data_root / "METRICS.json").read_text(encoding="utf-8"))
            self.assertEqual(stored["data_health"]["observations"], 3)
            self.assertEqual(result["forecast_metrics"]["resolved_count"], 1)
            self.assertTrue(math.isfinite(stored["series_metrics"]["capability_index"]["robust_surprise_z"]))

    @staticmethod
    def event(event_id: str) -> dict[str, object]:
        return {
            "event_id": event_id,
            "observed_at_utc": "2026-01-02T00:00:00Z",
            "published_at_utc": "2026-01-01T00:00:00Z",
            "effective_at_utc": None,
            "discovered_at_utc": "2026-01-02T00:00:00Z",
            "title": "Test event",
            "event_type": "research",
            "entities": [],
            "claim": "A test claim.",
            "source_urls": ["https://example.com/source"],
            "source_family_ids": ["example"],
            "primary_source": True,
            "verification_status": "verified",
            "confidence": 0.9,
            "novelty": 0.5,
            "impact": 0.5,
            "surprise": 0.5,
            "dimensions": [],
            "comparable_series_ids": ["capability_index"],
            "counterevidence": [],
            "notes": "",
        }

    @staticmethod
    def forecast(forecast_id: str) -> dict[str, object]:
        return {
            "forecast_id": forecast_id,
            "question": "Will the test resolve true?",
            "forecast_type": "binary",
            "probability": 0.8,
            "base_rate": 0.5,
            "created_at_utc": "2026-01-02T00:00:00Z",
            "evidence_cutoff_utc": "2026-01-02T00:00:00Z",
            "resolution_date_utc": "2026-02-01T00:00:00Z",
            "supersedes": None,
        }

    @staticmethod
    def write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
