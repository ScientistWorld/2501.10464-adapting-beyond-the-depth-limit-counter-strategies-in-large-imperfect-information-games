# Research Direction

## Research Problem

This benchmark concerns online opponent adaptation in imperfect-information games under depth-limited search. The scientific question is how to use a known opponent model beyond the immediate lookahead horizon without changing the underlying game.

## Core Contribution

The reproduced contribution is opponent-model-aware continuation evaluation at depth-limited leaves. Improvements should remain in the family of depth-limited game-solving methods that reason over future strategies or continuation values.

## Approach Scope

Work should focus on better continuation portfolios, better value estimation, improved robust trade-off solving, or extensions to additional imperfect-information games while preserving artifact-based evaluation.

## Out of Bounds

- Replacing the game-solving problem with supervised prediction of the paper's reported actions.
- Changing the fixed opponent or win definition to make the task easier.
- Using evaluation code that directly calls the submitted method instead of reading artifacts.
- Claiming improvement by omitting the baseline or shallow-depth settings.
