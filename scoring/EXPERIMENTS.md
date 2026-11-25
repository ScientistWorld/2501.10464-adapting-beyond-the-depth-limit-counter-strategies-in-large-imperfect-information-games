# Experiment Overview

All experiments use the same Battleships hiding game. Player 1 hides one 1x1 ship and wins only if its cell is the last one the opponent shoots. Methods run as solver programs against opponents served by the evaluator. Every score is computed by the evaluator from the hiding distributions the method returns.

## battleships_2x2_depth_limit

Can a player with a short lookahead exploit a fixed opponent whose exploitable behaviour only appears after that lookahead? The opponent shoots uniformly but always leaves one particular cell for last; the test uses that opponent on every cell of the board. The experiment compares win rates at shallow and deep depth limits. At shallow depths, methods that assume rational play beyond the horizon stay at the game value.

## battleships_2x2_tradeoff

Does the player trade gain against safety correctly as confidence in the opponent model changes? Same game and opponents. At low confidence (p = 0.10) the right answer stays safe against a rational opponent. At full confidence (p = 1.00) it fully exploits the fixed opponent. Both the benefit (gain) and the constraint (exploitability, and the combined robust objective) are measured.

## battleships_5x5_hidden_opponents

The scaled-up version. Does exploitation beyond the depth limit generalise to opponents the method has never seen, on a board where the opponent model can only be sampled within a fixed budget? The test holds 400 opponents from a family of biased shooters that delay different, randomly placed groups of cells. Their behaviour within the depth limit carries no information about which cells are delayed. The experiment measures:
- how much the method wins against each opponent at full confidence, and how often it finds the best hiding cell;
- at p = 0.10, the robust objective and the exploitability. The safe choice and the exploiting choice each win on about half the opponents, so both must be judged.

The best achievable values are known only to the evaluator. A finite budget leaves room above the reference: recovery of 1.0 would need perfect knowledge.
