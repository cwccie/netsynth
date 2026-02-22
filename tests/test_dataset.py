"""Tests for dataset building."""
import csv
import json
import tempfile
from pathlib import Path
from netsynth.dataset import build_dataset, export_json, export_jsonl, export_csv


class TestBuildDataset:
    def test_basic(self):
        records = build_dataset(count=20, seed=42)
        assert len(records) == 20
        assert all("config" in r for r in records)
        assert all("label" in r for r in records)

    def test_labels(self):
        records = build_dataset(count=50, invalid_ratio=0.5, seed=42)
        valid = sum(1 for r in records if r["label"] == "valid")
        invalid = sum(1 for r in records if r["label"] == "invalid")
        assert valid > 0
        assert invalid > 0

    def test_invalid_has_error_types(self):
        records = build_dataset(count=50, invalid_ratio=0.5, seed=42)
        for r in records:
            if r["label"] == "invalid":
                assert len(r["error_types"]) > 0


class TestExport:
    def test_json_export(self):
        records = build_dataset(count=5, seed=42)
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            path = f.name
        export_json(records, path)
        loaded = json.loads(Path(path).read_text())
        assert len(loaded) == 5
        Path(path).unlink()

    def test_jsonl_export(self):
        records = build_dataset(count=5, seed=42)
        with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
            path = f.name
        export_jsonl(records, path)
        lines = Path(path).read_text().strip().split("\n")
        assert len(lines) == 5
        Path(path).unlink()

    def test_csv_export(self):
        records = build_dataset(count=5, seed=42)
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            path = f.name
        export_csv(records, path)
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        assert len(rows) == 5
        assert "config" in rows[0]
        assert "label" in rows[0]
        Path(path).unlink()
