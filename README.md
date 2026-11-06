# Adapting Beyond the Depth Limit: Counter Strategies in Large Imperfect Information Games

<!-- scope-note -->
> [!NOTE]
> **Not a full reproduction of the paper.** This environment keeps the paper's core problem at a reduced scale so it is easy to run. It measures an AI scientist's idea and how well it is carried out, not the full research loop.

| This paper | Scientist World, the framework this environment belongs to |
|:---:|:---:|
| <a href="https://arxiv.org/abs/2501.10464"><img alt="This paper on arXiv" src="https://img.shields.io/badge/arXiv-2501.10464-b31b1b?logo=arxiv&logoColor=white"></a> | <a href="https://arxiv.org/abs/2611.08478"><img alt="Scientist World on arXiv" src="https://img.shields.io/badge/arXiv-2611.08478-b31b1b?logo=arxiv&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world"><img alt="Scientist World code" src="https://img.shields.io/badge/Code-Scientist_World-181717?logo=github&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world_cli"><img alt="Command line code" src="https://img.shields.io/badge/Code-Command_line-181717?logo=github&logoColor=white"></a> |

| **Paper ID** | [2501.10464](https://arxiv.org/abs/2501.10464) |
|:---|:---|
| **Domain** | Imperfect-information games / opponent adaptation |
| **TL;DR** | The paper introduces ABD, a depth-limited online game-solving method that uses opponent-specific matrix-valued leaf states to exploit known opponent mistakes beyond the search horizon. |

## Summary

The paper studies robust adaptation to known sub-rational opponents in large imperfect-information zero-sum games. Existing depth-limited methods assume rational continuation after the depth limit, which prevents them from using opponent-model information about later mistakes. ABD addresses this by using matrix-valued states whose continuation values incorporate the fixed opponent model. The paper reports strong gains in simplified Battleships, Leduc Hold'em, and a larger sampled Battleships setting.

## Problem

How can an online player in a large imperfect-information zero-sum game adapt to a known, sub-rational opponent while retaining protection against rational opponents? The key challenge is that online play often uses depth-limited search, so a useful method must still exploit opponent mistakes that occur after the immediate lookahead horizon.

## The paper's method

The paper proposes Adapting Beyond Depth-limit (ABD), an online robust-adaptation method for imperfect-information games. ABD is designed to exploit a known opponent's mistakes even when those mistakes occur beyond the current depth-limited search horizon.

## Key results of the paper

- In 2x2 Battleships, ABD reaches 1.00 win rate at depths 1-4, while CDBR remains at 0.25 for depths 1-2.
- In Leduc Hold'em, ABD improves gains against several structured fixed opponents, including 2.3 vs. 1.0 on S1 and 4.2 vs. 1.0 on S3.
- In 5x5 Battleships with noisy sampled values, best-response recovery rises from 83% with one sample to 100% with five samples.

## Run it

```bash
pip install sciworld
sw research 2501.10464 --mode innovate --agent claude-code
sw evaluate 2501.10464
```

## More

The full problem statement, method notes, evaluation protocol and reproduction log are in [DETAILS.md](DETAILS.md).

