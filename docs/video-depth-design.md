# CTS 04 film revision

Teach how one recursive call turns a bounded rectangle into a parent-indexed clock topology, and isolate which arrivals benefit from symmetry. Both language versions use the same scene IDs, cue boundaries and numerical fixtures. The original regular, recursive, displaced, shared-lead and teacher fixtures remain available. New fixtures add a third level, an aspect-ratio control and a wire-delay control.

## Evidence map

| Question | Scene IDs | Fixture and observable result |
|---|---|---|
| Which edges does one call own? | arguments, split, membership, path | regular: 2 horizontal + 4 vertical parent edges; D path 3+2. Teacher F is on x=6 and belongs to the lower-right region. Its tail is 4. |
| What changes in the recursive call? | recurse, depth | recursive: box [6,4,12,8], local increment 1.5+1. Sixteen path lengths 7.5. third: 64 identities S01–S64; lengths 8.75. |
| How much skew can equalization remove here? | direct, balance | Same 16 sinks, source and delay: shortest HV arrivals 2.5/4.5/5.5/7.5, four each. The H has sixteen arrivals at 7.5. Spread 5 → 0; latest unchanged. |
| What cost does that comparison expose? | budget | Per-sink path sums 80 vs 120, mean 5 vs 7.5. Shared edges recur in independent path sums. No conclusion about unique physical wire. |
| Does a square array matter? | aspect | Combined dimensions 20 in both tested rectangles; 12×8 gives 3+2 and 16×4 gives 4+1; same first-level length 5. |
| Which change breaks the balance? | offset, source, scale | D displacement adds 2 locally. Moving source adds 2 globally. Scaling delay by 0.25 leaves lengths fixed and gives arrivals 1.75 to 2.25. |
| Do irregular sinks retain zero skew? | teacher, limits | Teacher arrivals 8/7/8/7/8/9: B and D earliest, F latest. |

## Implementation and replication

scripts/export-data.mjs emits topology, sink identity paths and geometrical regions from the original engine. site/assets/comparison.mjs derives direct HV trajectories, per-level contributions, count histograms and per-sink trip budgets. tests/comparison.test.mjs checks both models against independent Python calculations using all eight fixtures, including all 64 third-level endpoints. Equality checks guard the examples claimed in the narration. The pre-existing 144 seeded cross-checks continue to cover general cases.

The renderer picks its teaching state from the real cue start/end times. Rectangle ownership, child calls, edge reveals, backward traversal, staged depth, direct HV trips, time distributions and cumulative sums use these states. Every histogram dot encodes one sink; both series share a proportional time axis. A local zoom changes the viewport to the selected child’s exact bounds, and the current pseudocode line follows horizontal and vertical branch progress. Numerical comparison rows come from the exported cases.
