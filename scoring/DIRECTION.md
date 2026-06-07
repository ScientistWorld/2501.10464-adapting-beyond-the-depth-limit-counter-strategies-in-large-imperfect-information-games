# Research Direction

## Research Problem

This benchmark concerns online opponent adaptation in imperfect-information games under depth-limited search. The scientific question is how to use a known opponent model beyond the immediate lookahead horizon without changing the underlying game.

## Allowed Direction

Improvements should remain in the family of online game-solving methods for imperfect-information games. A valid submission should use the fixed-opponent information during decision making and should explicitly report both payoff against that opponent and safety against rational play.

## Approach Scope

Work may improve the decision rule, the opponent-model use, the robustness trade-off, or the coverage of additional imperfect-information game settings while preserving artifact-based evaluation.

## Out of Bounds

- Replacing the game-solving problem with supervised prediction of the paper's reported actions.
- Changing the fixed opponent or win definition to make the task easier.
- Using evaluation code that directly calls the submitted method instead of reading artifacts.
- Claiming improvement by omitting the baseline or shallow-depth settings.
