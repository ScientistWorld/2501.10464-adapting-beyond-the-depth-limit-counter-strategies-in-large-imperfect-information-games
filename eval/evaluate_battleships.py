#!/usr/bin/env python3
"""Evaluate method artifacts for the Battleships reproduction."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


DEPTH_METRICS = {
    "1": "winrate_depth1",
    "2": "winrate_depth2",
    "3": "winrate_depth3",
    "4": "winrate_depth4",
}


def load_artifact(path: Path) -> tuple[str, dict[str, float]]:
    data = json.loads(path.read_text())
    method = data["method"]
    metrics = {}
    for depth, metric_name in DEPTH_METRICS.items():
        if depth in data["results"]:
            metrics[metric_name] = float(data["results"][depth]["winrate"])
    return method, metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("scoring/scores.json"))
    args = parser.parse_args()

    methods = {}
    for artifact in args.artifacts:
        method, metrics = load_artifact(artifact)
        methods[method] = metrics

    scores = {
        "experiments": {
            "battleships_2x2_depth_limit": {
                "results": methods,
            }
        }
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
