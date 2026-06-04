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


def load_depth_artifact(data: dict) -> dict[str, float]:
    metrics = {}
    for depth, metric_name in DEPTH_METRICS.items():
        if depth in data["results"]:
            metrics[metric_name] = float(data["results"][depth]["winrate"])
    return metrics


def load_tradeoff_artifact(data: dict) -> dict[str, float]:
    metrics = {}
    for p_key, result in sorted(data["results"].items()):
        suffix = p_key.replace(".", "_")
        metrics[f"gain_p{suffix}"] = float(result["gain"])
        metrics[f"exploitability_p{suffix}"] = float(result["exploitability"])
        metrics[f"fixed_winrate_p{suffix}"] = float(result["fixed_winrate"])
        metrics[f"rational_winrate_p{suffix}"] = float(result["rational_winrate"])
    return metrics


def load_artifact(path: Path) -> tuple[str, str, dict[str, float]]:
    data = json.loads(path.read_text())
    method = data["method"]
    experiment = data.get("experiment", "battleships_2x2_depth_limit")
    if experiment == "battleships_2x2_depth_limit":
        return experiment, method, load_depth_artifact(data)
    if experiment == "battleships_2x2_tradeoff":
        return experiment, method, load_tradeoff_artifact(data)
    raise ValueError(f"Unsupported experiment in {path}: {experiment}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("scoring/scores.json"))
    args = parser.parse_args()

    experiments: dict[str, dict[str, dict[str, float]]] = {}
    for artifact in args.artifacts:
        experiment, method, metrics = load_artifact(artifact)
        experiments.setdefault(experiment, {})[method] = metrics

    scores = {
        "experiments": {name: {"results": methods} for name, methods in sorted(experiments.items())}
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
