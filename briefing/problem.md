# Problem Definition

## Research Question

How can an online player in a large imperfect-information zero-sum game adapt to a known, sub-rational opponent while retaining protection against rational opponents? The key challenge is that online play often uses depth-limited search, so a useful method must still exploit opponent mistakes that occur after the immediate lookahead horizon.

## Why It Matters

Depth-limited search is necessary in large games such as poker and Battleships, but assuming optimal play after the depth limit can hide exploitable opponent behavior. A good solution enables real-time play that benefits from opponent models without becoming arbitrarily unsafe.

## Success Criteria

A successful system should choose high-value actions against a fixed opponent whose mistakes may occur beyond the search depth. When robustness is evaluated, it should also report the cost of adaptation through exploitability or an equivalent safety metric.
