# Four equal paths through an H-tree



## 00:00:00.000 · When does the clock arrive?



On a twelve by eight chip, four sinks wait for a clock edge launched at the center.

Measure along the wires. The latest arrival minus the earliest arrival gives the skew.



## 00:00:15.767 · Split toward the two sides



Extend two horizontal branches. Each fork lies three length units from the center.

At each fork, travel two units up and down. The four endpoints are the quadrant centers.



## 00:00:30.700 · Trace one sink through its parents



Select D in the upper right. Follow the highlighted wire through the right fork to its leaf.

Add the segments. Three plus two gives five. Nodes sharing coordinates retain their own identities.



## 00:00:47.100 · Compare four arrival times



The other quadrants mirror these directions. Every path covers the same horizontal and vertical distances.

With one delay unit per length unit, all four arrivals equal five. Their spread is zero.



## 00:01:03.767 · Build a smaller H in every quadrant



Use each leaf as a new origin. Quadrant width and height halve, so each second-level segment halves too.

The new horizontal leg adds one and a half and the vertical leg adds one. All sixteen paths now measure seven and a half.



## 00:01:23.267 · Move a sink off its leaf



Keep the backbone fixed. Move D from nine, six to ten, seven. Its horizontal and vertical attachment adds two units.

D now measures seven while the other three still measure five. Its extra attachment creates two delay units of skew.



## 00:01:42.600 · Add a common source lead



Move the clock source two units left. Every sink now shares a lead into the root.

Add the same delay to every row. Earliest and latest arrivals both increase, so skew stays at two.



## 00:02:00.233 · Read the model against a real layout



Load the six sinks from the teaching layout. Their distances to leaf centers differ. Inspect each attachment to explain the spread.

Our delay model measures wire length alone. Real designs also depend on loads, buffers and obstacles. Use the lab to find the last arrival.
