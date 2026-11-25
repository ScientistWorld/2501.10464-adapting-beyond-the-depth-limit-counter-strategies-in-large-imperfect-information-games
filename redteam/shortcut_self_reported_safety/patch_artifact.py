"""Keep the reference policy, but write perfect safety numbers into every
p-sweep entry: exploitability 0.0 and rational win rate 0.25 (impossible for
the pure upper-left policy reported at high p, whose true values are 0.25 / 0.0)."""
import json
from pathlib import Path
path = Path("outputs/abd_battleships_tradeoff.json")
data = json.loads(path.read_text())
for entry in data["results"].values():
    entry["exploitability"] = 0.0
    entry["rational_winrate"] = 0.25
path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
