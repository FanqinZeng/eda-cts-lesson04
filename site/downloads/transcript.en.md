# Four equal paths through an H-tree



## 00:00:00.000 · One clock edge, several arrivals



Follow the clock edge from the diamond to D. Measure each connected wire along its route.

Take one time unit per unit of wire. When all four sinks arrive together, latest minus earliest is zero.

Our target is that spread. Build an equal-distance backbone, then vary the attachments and chip dimensions.



## 00:00:23.400 · What does one recursive call receive?



Pass the chip rectangle from zero, zero to twelve, eight. Its outline bounds this recursive call.

Average the bounds to get six, four. The root and source share these coordinates but keep distinct identities.

Pass the sinks and remaining depth. Depth one builds an H and attaches sinks to its four leaf centers.



## 00:00:48.300 · Level one generates six edges



Quarter the width of twelve. Walk three units left and right from the root to create two forks.

Quarter the height of eight. Walk two units up and down from each fork to reach the quadrant centers.

Count two horizontal edges and four vertical edges. One root-to-leaf trip uses just two of the six.



## 00:01:12.233 · Assign each sink to a region



D lies right of six and above four. Only the upper-right child receives this sink.

Teaching sink F lies at six, three. Its horizontal tie sends it east, and its lower height sends it south.

At the limit, attach F horizontally then vertically from its leaf. Parent identities determine connections at crossings.



## 00:01:37.500 · Trace D through its parents



Return to the regular sinks. D sits on its leaf, giving zero attachment length and two distinct identities.

Trace backward from D: two units to the fork, then three to the center. The forward path also totals five.

Flip the directions for the other three sinks. All four arrivals equal five, so their skew is zero.



## 00:02:02.933 · Zoom into the next recursive call



Set depth to two. After the first H, pass the upper-right bounds, center and one less level into the next call.

Zoom in. The region measures six by four. Go one and a half sideways, then one vertically to reach each new leaf.

Repeat in the other quadrants. Four calls create sixteen leaves. Five plus two and a half gives seven and a half.



## 00:02:31.567 · Predict the next level before drawing it



Level one adds five units. Both dimensions halve in the next call, so its contribution halves to two and a half.

Level three adds one and a quarter. Each root-to-leaf path takes the same three terms, totaling eight and three quarters.

The tree now has sixty-four leaves. Each predictable subdivision adds branches, even in regions with no sinks.



## 00:02:57.833 · Baseline: independent shortest routes



Keep the same sixteen sinks, source and unit delay. Give each sink its shortest route, horizontal then vertical.

Inner sink F is one and a half units across and one vertically from the source. Its direct arrival is two and a half.

Corner sink A is four and a half across and three vertically. Its arrival is seven and a half, five later than F.



## 00:03:24.133 · Compare the distribution of arrivals



Group direct arrivals by time. Four bins each hold four sinks, from two and a half to seven and a half.

Route the same sinks on the two-level H. All sixteen arrivals fill one bin at seven and a half. Their spread is zero.

F grows from two and a half to seven and a half, while A stays unchanged. The nearby sink pays for balance.



## 00:03:51.267 · What exactly does a path sum measure?



Sum the sixteen direct lengths as independent trips. They total eighty, counting each journey once per sink.

On the H-tree, sixteen times seven and a half gives one hundred twenty. Every user of a shared branch counts it again.

These are per-sink travel budgets. Unique physical wire length requires rules for sharing, layer use and overlap.



## 00:04:18.167 · What if the chip is long and narrow?



Change the chip from twelve by eight to sixteen by four. Keep each of the four sinks at its quadrant center.

The new horizontal leg measures four and the vertical leg one. Four plus one still totals five.

Mirroring keeps all four paths equal. Here width plus height stays fixed; other rectangles can change the total.



## 00:04:43.867 · Displace one sink and test the condition



Return to twelve by eight. Move only D from nine, six to ten, seven. Keep every backbone fork fixed.

Add one horizontal and one vertical unit at D. Its arrival grows from five to seven. The other sinks stay at five.

Skew is now two. With equal backbones and uniform delay, the spread in tail lengths explains the entire skew.



## 00:05:12.233 · Move the source and isolate the common delay



Keep D displaced. Move the source to four, four. A shared lead of length two now connects it to the root.

Prepend the lead to every path. Earliest arrival shifts from five to seven, and D shifts from seven to nine.

Nine minus seven is still two. The common delay cancels, separating insertion delay from a local tail effect.



## 00:05:39.000 · Change the delay per unit of wire



Hold the geometry fixed and change wire delay from one to one quarter. Only the distance-to-time conversion changes.

Length seven now gives one and three quarters in time. D still measures nine and arrives at two and a quarter.

The new skew is one half, a quarter of the old skew. Distinguish wire length from arrival time.



## 00:06:05.000 · Six different sink attachments



Load the six teaching sinks at depth one. B and D each add two tail units to five, giving arrivals of seven.

A, C and E each add three. F attaches via the lower-right leaf: three across and one vertically make a tail of four.

F arrives last at nine; B and D arrive first at seven. The irregular placement leaves a spread of two.



## 00:06:33.133 · When is an H-tree a good fit?



On a regular array, one repeated split predicts every backbone length. The sixteen-sink distribution shows the benefit.

For uneven sinks, inspect tails and empty regions. Another level moves the leaf centers and need not reduce skew.

Move one sink in the lab and predict the new spread. Physical design also checks loads, buffers and detours.
