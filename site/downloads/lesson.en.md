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
