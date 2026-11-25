"""Helpers shared by the hardening variant/shortcut solvers (not part of the gym)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from data.battleships import Instance, Oracle, serve, uniform_policy  # noqa: E402,F401
import method.abd_battleships as abd  # noqa: E402,F401
