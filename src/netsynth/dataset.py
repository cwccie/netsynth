"""Dataset builder for ML training."""
from __future__ import annotations
import json
import csv
import logging
from pathlib import Path
from typing import Any

from netsynth.generator import ConfigGenerator

logger = logging.getLogger(__name__)


def build_dataset(count: int = 100, platform: str = "cisco_ios",
                  invalid_ratio: float = 0.3,
                  seed: int | None = None) -> list[dict[str, Any]]:
    """Build a labeled dataset."""
    gen = ConfigGenerator(seed=seed)
    configs = gen.generate_batch(
        count=count, platform=platform, invalid_ratio=invalid_ratio, seed=seed,
    )

    records = []
    for i, cfg in enumerate(configs):
        records.append({
            "id": i,
            "config": cfg.config,
            "hostname": cfg.hostname,
            "platform": cfg.platform,
            "routing": cfg.routing,
            "is_valid": cfg.is_valid,
            "mutations": cfg.mutations,
            "label": "valid" if cfg.is_valid else "invalid",
            "error_types": cfg.mutations if not cfg.is_valid else [],
        })

    valid = sum(1 for r in records if r["is_valid"])
    invalid = len(records) - valid
    logger.info("Generated dataset: %d total (%d valid, %d invalid)", len(records), valid, invalid)
    return records


def export_json(records: list[dict], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(records, f, indent=2)
    logger.info("Exported %d records to %s", len(records), path)


def export_jsonl(records: list[dict], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")
    logger.info("Exported %d records to %s", len(records), path)


def export_csv(records: list[dict], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "id", "hostname", "platform", "routing", "is_valid", "label", "error_types", "config",
    ]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            row = {**record, "error_types": ",".join(record.get("error_types", []))}
            writer.writerow(row)
    logger.info("Exported %d records to %s", len(records), path)
