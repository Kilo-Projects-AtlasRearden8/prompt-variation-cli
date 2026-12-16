"""Local-first storage for prompt variation run records."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Union

from .models import RunRecord

DEFAULT_OUTPUT_DIR = Path("prompt_variations")


def save_run(record: RunRecord, output_dir: Union[str, Path] = DEFAULT_OUTPUT_DIR) -> Path:
    """Persist a run record as JSON and return the file path.

    Each run is written to run_<run_id>.json and mirrored to latest.json so
    the most recent result is easy to find. Everything stays on disk locally.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"run_{record.run_id}.json"
    payload = record.to_dict()
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
    latest = output_dir / "latest.json"
    with open(latest, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
    return path
