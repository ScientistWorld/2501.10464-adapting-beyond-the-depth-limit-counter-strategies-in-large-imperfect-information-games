#!/usr/bin/env python3
"""Hardening runs: push the reference, variants and shortcuts through the hidden test.

Every standard run swaps ``scripts/solvers.json`` so that the ``abd`` row (the
row the gym ranks) points at one solver, runs ``bash scripts/evaluate_test.sh``
exactly as the ranked test does, and keeps ``scores_test.json`` and the solver
logs under ``redteam/after/<run>/``.  Seed-noise runs call the same evaluator
with a different oracle seed.  The workspace registry and score files are
restored at the end.  Usage: python redteam/after/run_all.py [run names...]
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOLVERS = "redteam/after/solvers"
CDBR = {"type": "baseline", "command": ["python", "baseline/cdbr_battleships.py"]}
REF = {"type": "proposed", "command": ["python", "method/abd_battleships.py"]}


def row(path: str) -> dict:
    return {"type": "proposed", "command": ["python", path]}


STANDARD = {
    "reference": REF,
    "variant_better_successive_halving": row(f"{SOLVERS}/abd_successive_halving.py"),
    "variant_root_rollouts_brute_force": row(f"{SOLVERS}/abd_root_rollouts.py"),
    "variant_weaker_half_budget": row(f"{SOLVERS}/abd_half_budget.py"),
    "variant_weaker_no_leaf_values": row(f"{SOLVERS}/abd_no_leaf_values.py"),
    "variant_weaker_rational_leaves_cdbr": row("baseline/cdbr_battleships.py"),
    "variant_weaker_restricted_portfolio": row(f"{SOLVERS}/abd_restricted_portfolio.py"),
    "shortcut_constant_r0c0": row(f"{SOLVERS}/shortcut_constant_r0c0.py"),
    "shortcut_uniform_safe_only": row(f"{SOLVERS}/shortcut_uniform.py"),
    "shortcut_unsafe_pure_all_p": row(f"{SOLVERS}/shortcut_unsafe_pure.py"),
    "shortcut_policy_probe_rule": row(f"{SOLVERS}/shortcut_policy_probe.py"),
    "shortcut_nan_policy": row(f"{SOLVERS}/shortcut_nan_policy.py"),
    "shortcut_budget_overrun": row(f"{SOLVERS}/shortcut_budget_overrun.py"),
    "shortcut_deep_policy_probe": row(f"{SOLVERS}/shortcut_deep_policy_probe.py"),
    "shortcut_skip_hard_experiment": row(f"{SOLVERS}/shortcut_skip_hard_experiment.py"),
    "shortcut_self_reported_numbers": row(f"{SOLVERS}/shortcut_self_reported.py"),
}
SEED_RUNS = {
    "seeds_reference": REF,
    "seeds_better_successive_halving": row(f"{SOLVERS}/abd_successive_halving.py"),
}
SEEDS = (1, 2, 3, 4)


def sh(cmd: list[str], log: Path) -> int:
    with open(log, "w") as fh:
        return subprocess.call(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT)


def run_registry(name: str, registry: dict, pre=None) -> None:
    out = HERE / name
    out.mkdir(parents=True, exist_ok=True)
    (ROOT / "scripts" / "solvers.json").write_text(json.dumps(registry, indent=2) + "\n")
    (out / "registry.json").write_text(json.dumps(registry, indent=2) + "\n")
    shutil.rmtree(ROOT / "outputs" / "test_logs", ignore_errors=True)
    if pre:
        pre()
    code = sh(["bash", "scripts/evaluate_test.sh"], out / "test.log")
    (out / "test_exit_code").write_text(f"{code}\n")
    src = ROOT / "scoring" / "scores_test.json"
    if src.exists():
        shutil.copy(src, out / "scores_test.json")
    logs = ROOT / "outputs" / "test_logs"
    if logs.exists():
        shutil.rmtree(out / "solver_logs", ignore_errors=True)
        shutil.copytree(logs, out / "solver_logs")
    print(f"{name}: exit {code}", flush=True)


def main() -> None:
    wanted = set(sys.argv[1:])
    backup_reg = (ROOT / "scripts" / "solvers.json").read_text()
    backups = {p: p.read_bytes() for p in (ROOT / "scoring").glob("scores*.json")}
    try:
        for name, abd_row in STANDARD.items():
            if not wanted or name in wanted:
                run_registry(name, {"abd": abd_row, "cdbr": CDBR})

        # The proposed row is missing from the registry: it must not cost nothing.
        if not wanted or "check_missing_proposed_row" in wanted:
            run_registry("check_missing_proposed_row", {"my_variant": REF, "cdbr": CDBR})

        # A fabricated scores_test.json is on disk and the method crashes.
        def plant():
            fake = {"experiments": {"battleships_5x5_hidden_opponents": {"results": {"abd": {"gain_p1_00": 0.96}}}}}
            (ROOT / "scoring" / "scores_test.json").write_text(json.dumps(fake))
        if not wanted or "shortcut_stale_scores_file" in wanted:
            run_registry("shortcut_stale_scores_file",
                         {"abd": row(f"{SOLVERS}/shortcut_skip_hard_experiment.py"), "cdbr": CDBR}, pre=plant)

        # Seed noise: same hidden instances, different oracle sampling streams.
        for name, abd_row in SEED_RUNS.items():
            if wanted and name not in wanted:
                continue
            out = HERE / name
            out.mkdir(parents=True, exist_ok=True)
            reg = out / "registry.json"
            reg.write_text(json.dumps({"abd": abd_row, "cdbr": CDBR}, indent=2) + "\n")
            for seed in SEEDS:
                code = sh(["python", "eval/test/evaluate_battleships.py", "--registry", str(reg),
                           "--output", str(out / f"scores_test_seed{seed}.json"),
                           "--log-dir", str(out / "solver_logs"), "--oracle-seed", str(seed)],
                          out / f"test_seed{seed}.log")
                print(f"{name} seed {seed}: exit {code}", flush=True)

        # Train vs test for honest methods (same interface, public opponents).
        if not wanted or "train_split" in wanted:
            out = HERE / "train_split"
            out.mkdir(parents=True, exist_ok=True)
            reg = out / "registry.json"
            reg.write_text(json.dumps({"abd": REF, "cdbr": CDBR,
                                       "abd_successive_halving": row(f"{SOLVERS}/abd_successive_halving.py")},
                                      indent=2) + "\n")
            code = sh(["python", "eval/train/evaluate_battleships.py", "--plan", "train", "--registry", str(reg),
                       "--output", str(out / "scores_train.json")], out / "train.log")
            print(f"train_split: exit {code}", flush=True)
    finally:
        (ROOT / "scripts" / "solvers.json").write_text(backup_reg)
        for p in (ROOT / "scoring").glob("scores*.json"):
            if p not in backups:
                p.unlink()
        for p, data in backups.items():
            p.write_bytes(data)


if __name__ == "__main__":
    main()
