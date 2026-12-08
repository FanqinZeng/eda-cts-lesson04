# Clock skew in a recursive H-tree

A clock edge launches once at CLK. Four registers can sample at the same model time even though they occupy different coordinates. The quantity to compare is each sink’s travel time along the connected clock network. The total wire in the network answers a different question because a shared segment contributes to several paths.

## Draw the first H on paper

Use a rectangle from (0,0) to (12,8), with y increasing upwards. Its center (6,4) is the tree root. Move left to (3,4) and right to (9,4). From each fork extend 2 units upward and downward. The resulting four leaves are A (3,2), B (9,2), C (3,6) and D (9,6). A tree node has an identity and a parent. A line crossing, or two endpoints occupying one coordinate, does not introduce another parent.

Follow D backwards: D → upper-right leaf → (9,4) → (6,4) → CLK. CLK and root coincide in this example, and so do D and its leaf. These zero-length connections preserve distinct roles. Counting horizontal and vertical segment lengths gives 0 + 3 + 2 + 0 = 5. A diagonal Euclidean distance from source to sink would omit the routing constraint.

## Repeat inside each quadrant

Every 6 × 4 quadrant has its own center at the previous leaf. Repeat the same two splits to create four new leaves per quadrant. Each root-to-leaf path gains 6/4 + 4/4 = 2.5 units. Sixteen regular sinks therefore have path length 7.5. At level k (starting at one), the legs have lengths W/(4 × 2^(k−1)) and H/(4 × 2^(k−1)). At depth m the balanced backbone length is (W+H)/2 × (1−2^(−m)). At depth three a 12 × 8 chip has 64 leaves with backbone length 8.75. The lab builds the whole skeleton, including empty quadrants.

## Connect actual sinks

Descend by position. At each center choose east when x equals the center x and north when y equals the center y. Attach from the selected leaf center by a horizontal leg followed by a vertical leg. For a sink at (6,4) the depth-one tie therefore selects (9,6). The attachment measures 3 + 2, even though the sink is drawn on top of the root. The explicit parent chain enforces the assignment.

In the off-grid case D moves to (10,7), still in the upper-right quadrant. Its two attachment legs add |10−9| + |7−6| = 2. Its length becomes 7. With wire delay d=1 time unit per length unit the four arrivals are 5, 5, 5, 7, and skew = max − min = 2. Multiplying d by 0.25 scales every arrival and the skew by 0.25.

## Move the common clock source

Moving CLK from (6,4) to (4,4) adds two length units to every branch before it reaches the root. For displaced D the arrivals become 7, 7, 7, 9. Compare the absolute delay of 9 to the relative spread of 2. Equal skew can coexist with different insertion delays. Even with d=0 the network still contains wire, but every arrival time becomes zero.

## Audit the six-sink teaching layout

At depth one, d=1, and CLK=(6,4), copy the placement coordinates directly from tiny_cts.json. Attachments A–F measure 3, 2, 3, 2, 3, 4. Add the common backbone length of 5 to obtain 8, 7, 8, 7, 8, 9. B and D are earliest and F is latest. F lies on x=6 and attaches through the eastern lower leaf. Reorder the sink list and the same named sinks retain their arrival times.

## What the reconstruction measures

The pinned teaching transcript motivates alternating directions. Its common solver draws recursive central crosses, deduplicates coordinate segments and attaches to nearby vertices. Its endpoint graph does not split every geometric crossing. The physical presence of crossing lines alone cannot prove reachability. This lesson implements a canonical recursive H with named parent edges, geometric quadrant membership and explicit attachments. It is a teaching reconstruction of the topology.

The uniform per-unit wire-delay model ignores buffer delays, coupling, sink load, obstacles, variation and slew. A real equal-length clock network can have measurable skew. For irregular layouts the H may spend substantial wire reaching empty regions. Real CTS tools choose topology, buffers and routing alongside timing constraints.

## Experiment and reproduce

Start with the four regular sinks. Increase depth while keeping the same four coordinates, then load the two-level array. Changing the tree depth alone does not move the sinks to its new leaf centers. Predict which experiments preserve the arrival spread. Then compare against the downloadable Python function solve(case). It descends rectangles independently for each sink, while the web engine first constructs the complete tree. The JSON fixtures record the box, source, depth, scalar delay and named sink coordinates.

## Trace the recursive call by hand

Start with rectangle [0,0,12,8], center (6,4), two remaining levels, and sixteen regular sinks. After the first splits the upper-right child owns [6,4,12,8], center (9,6), one remaining level. Its horizontal forks sit at (7.5,6) and (10.5,6). The next four child centers are (7.5,5), (7.5,7), (10.5,5) and (10.5,7). Each call at remaining depth zero attaches its assigned sinks there. The first pair of legs contributes 3+2, the next pair 1.5+1. A third level contributes just 0.75+0.5. On the 64-sink regular fixture all paths therefore measure 8.75.

## What does the balanced tree buy on the same sixteen sinks?

Keep the source at (6,4), leave all sink coordinates fixed, and take d=1 in both models. The direct baseline gives each sink a separate shortest horizontal-then-vertical route. Inner sink F at (4.5,3) takes 1.5+1=2.5 units. Corner A at (1.5,1) takes 4.5+3=7.5. Grouping all sixteen arrival times gives four sinks at each of 2.5, 4.5, 5.5 and 7.5. The skew is 7.5−2.5=5.

Run the same sinks through the two-level H. All sixteen arrive at 7.5. The latest arrival remains 7.5 while skew falls to zero. The direct mean distance is 5; the H-tree mean is 7.5. Trace F to see the trade-off: the tree supplies a longer connected route to a nearby point. Synchronization improves in this model while some individual arrivals get later.

To reproduce the comparison in the Python workspace, select the regular reference sample and append this code after the existing example.

```python
from collections import Counter
case['depth'] = 2
case['sinks'] = [
    dict(id=chr(65+i), x=1.5+3*(i%4), y=1+2*(i//4))
    for i in range(16)
]
sx, sy = case['source']
direct = [abs(s['x']-sx)+abs(s['y']-sy) for s in case['sinks']]
tree = [p['length'] for p in solve(case)['paths'].values()]
print(sorted(Counter(direct).items()), sum(direct))
print(sorted(Counter(tree).items()), sum(tree))
```

The independent journeys sum to 80 under the baseline and 120 on the H. A shared segment appears once for every sink whose path uses it. These travel budgets cannot establish which design uses less unique physical wire. That comparison needs a routing layer model, rules for overlap, and an accounting convention for the physically shared conductors.

## Separate aspect ratio, launch position and delay scaling

Change only the rectangle shape and rescale the sink array and source with it. A 16 × 4 rectangle gives horizontal legs of 4 and vertical legs of 1. Each regular leaf still lies 5 units from the root. Here the sum of the dimensions happens to equal that of the 12 × 8 chip. For other rectangular dimensions equality across leaves persists even when the common length changes.

Next use the displaced D fixture. Shifting the source two units left changes the earliest and latest arrivals from 5 and 7 to 7 and 9. The common lead shifts every arrival equally. Hold those new paths fixed and change the uniform delay to 0.25. Earliest and latest now become 1.75 and 2.25, with skew 0.5. Geometry did not change during that final experiment.

The downloadable fixtures named recursive, third, aspect, lead, scale and teacher capture the comparisons. For a physical implementation, also measure loads, buffers, variation and detours. An extra H level may produce unnecessary empty branches or change the sink attachments.
