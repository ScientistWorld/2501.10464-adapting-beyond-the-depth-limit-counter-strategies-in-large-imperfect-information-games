# Overview

- **Paper ID:** 2501.10464
- **Title:** Adapting Beyond the Depth Limit: Counter Strategies in Large Imperfect Information Games
- **Domain:** Imperfect-information games / opponent adaptation
- **TL;DR:** The paper introduces ABD, a depth-limited online game-solving method that uses opponent-specific matrix-valued leaf states to exploit known opponent mistakes beyond the search horizon.

## Short Summary

The paper studies robust adaptation to known sub-rational opponents in large imperfect-information zero-sum games. Existing depth-limited methods assume rational continuation after the depth limit, which prevents them from using opponent-model information about later mistakes. ABD addresses this by using matrix-valued states whose continuation values incorporate the fixed opponent model. The paper reports strong gains in simplified Battleships, Leduc Hold'em, and a larger sampled Battleships setting.

## Key Results

- In 2x2 Battleships, ABD reaches 1.00 win rate at depths 1-4, while CDBR remains at 0.25 for depths 1-2.
- In Leduc Hold'em, ABD improves gains against several structured fixed opponents, including 2.3 vs. 1.0 on S1 and 4.2 vs. 1.0 on S3.
- In 5x5 Battleships with noisy sampled values, best-response recovery rises from 83% with one sample to 100% with five samples.
