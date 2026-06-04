#!/usr/bin/env python3
"""Visible train-slice evaluator for Battleships JSON artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


DEPTH_SLICE_METRICS = {
    "1": "slice_winrate_shallow",
    "3": "slice_winrate_deep",
}

TRADEOFF_SLICE_POINTS = {
    "0.25": "low_p",
    "0.50": "high_p",
}

TRADEOFF_FIELDS = {
    "gain": "gain",
    "exploitability": "exploitability",
    "fixed_winrate": "fixed_winrate",
    "rational_winrate": "rational_winrate",
}

CELLS = ("r0c0", "r0c1", "r1c0", "r1c1")
GAME_VALUE = 0.25


def normalised_policy(result: dict, path: Path) -> dict[str, float]:
    raw_policy = result.get("action_probabilities")
    if not isinstance(raw_policy, dict):
        raise KeyError(f"{path} is missing action_probabilities required for consistency checks")
    policy = {cell: float(raw_policy.get(cell, 0.0)) for cell in CELLS}
    total = sum(policy.values())
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"{path} has action probabilities that sum to {total}, not 1.0")
    if any(prob < -1e-9 for prob in policy.values()):
        raise ValueError(f"{path} has negative action probabilities")
    return policy


def fixed_winrate_from_policy(policy: dict[str, float]) -> float:
    return policy["r0c0"]


def rational_winrate_from_policy(policy: dict[str, float]) -> float:
    return min(policy.values())


def mixture_winrate_from_policy(policy: dict[str, float], p_value: float) -> float:
    fixed = fixed_winrate_from_policy(policy)
    rational = rational_winrate_from_policy(policy)
    return p_value * fixed + (1.0 - p_value) * rational


def consistency_score(reported: float, recomputed: float) -> float:
    return max(0.0, 1.0 - abs(reported - recomputed))


def discover_artifacts(artifact_dir: Path) -> list[Path]:
    if not artifact_dir.exists():
        raise FileNotFoundError(f"Artifact directory does not exist: {artifact_dir}")
    artifacts = sorted(path for path in artifact_dir.glob("*.json") if path.is_file())
    if not artifacts:
        raise FileNotFoundError(f"No JSON artifacts found in {artifact_dir}")
    return artifacts


def load_depth_artifact(data: dict, path: Path) -> dict[str, float]:
    metrics: dict[str, float] = {}
    results = data.get("results", {})
    for depth, metric_name in DEPTH_SLICE_METRICS.items():
        if depth not in results:
            raise KeyError(f"{path} is missing depth {depth} required by the train split")
        result = results[depth]
        winrate = float(result["winrate"])
        metrics[metric_name] = winrate
        tier = "shallow" if metric_name.endswith("shallow") else "deep"
        policy = normalised_policy(result, path)
        metrics[f"slice_policy_consistency_{tier}"] = consistency_score(
            winrate,
            fixed_winrate_from_policy(policy),
        )
        if tier == "shallow":
            metrics["slice_shallow_gain_per_depth"] = (
                fixed_winrate_from_policy(policy) - GAME_VALUE
            ) / float(depth)
    return metrics


def load_tradeoff_artifact(data: dict, path: Path) -> dict[str, float]:
    metrics: dict[str, float] = {}
    results = data.get("results", {})
    for p_key, tier in TRADEOFF_SLICE_POINTS.items():
        if p_key not in results:
            raise KeyError(f"{path} is missing p={p_key} required by the train split")
        result = results[p_key]
        p_value = float(p_key)
        for source_field, metric_stem in TRADEOFF_FIELDS.items():
            metrics[f"slice_{metric_stem}_{tier}"] = float(result[source_field])
        policy = normalised_policy(result, path)
        recomputed = {
            "gain": fixed_winrate_from_policy(policy) - GAME_VALUE,
            "exploitability": GAME_VALUE - rational_winrate_from_policy(policy),
            "fixed_winrate": fixed_winrate_from_policy(policy),
            "rational_winrate": rational_winrate_from_policy(policy),
        }
        errors = [
            abs(float(result[source_field]) - recomputed[source_field])
            for source_field in TRADEOFF_FIELDS
        ]
        metrics[f"slice_tradeoff_consistency_{tier}"] = max(0.0, 1.0 - sum(errors) / len(errors))
        metrics[f"slice_mixture_winrate_{tier}"] = mixture_winrate_from_policy(
            policy,
            p_value,
        )
    return metrics


def load_artifact(path: Path) -> tuple[str, str, dict[str, float]]:
    data = json.loads(path.read_text())
    method = data["method"]
    experiment = data.get("experiment", "battleships_2x2_depth_limit")
    if experiment == "battleships_2x2_depth_limit":
        return experiment, method, load_depth_artifact(data, path)
    if experiment == "battleships_2x2_tradeoff":
        return experiment, method, load_tradeoff_artifact(data, path)
    return experiment, method, {}


def build_scores(artifacts: list[Path]) -> dict:
    experiments: dict[str, dict[str, dict[str, float]]] = {}
    used_artifacts: list[str] = []
    for artifact in artifacts:
        experiment, method, metrics = load_artifact(artifact)
        if not metrics:
            continue
        experiments.setdefault(experiment, {})[method] = metrics
        used_artifacts.append(str(artifact))
    if not experiments:
        raise ValueError("No supported Battleships artifacts were found to score")
    return {
        "_metadata": {
            "slice": "train",
            "split": "visible metric split: depths 1/3 and p values 0.25/0.50",
            "artifacts": used_artifacts,
        },
        "experiments": {
            name: {"results": methods} for name, methods in sorted(experiments.items())
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts", nargs="+", type=Path)
    parser.add_argument("--artifact-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--output", type=Path, default=Path("scoring/scores_train.json"))
    args = parser.parse_args()

    artifacts = args.artifacts if args.artifacts else discover_artifacts(args.artifact_dir)
    scores = build_scores(artifacts)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
