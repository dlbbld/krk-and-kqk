# KRK half-board rank/file switching comparison

**Status, 2026-11-12:** Daniel dropped the switching extension from the
written instructions; see the
[decision record](krk-half-wording-and-switch-removal-2026-11-12.md). The
table below predates phase zero. With phase zero the current core has mean
**18.144** and the switching variant **16.771**; both maxima are unchanged
(37 and 31). The experimental combination was not measured again.

All four versions guarantee mate from the same **175,168 legal White-to-move
starts** under the stated starting assumptions. For each start, the longest
game includes every permitted White choice and every legal Black reply. The
mean averages those longest game lengths across all starts.

| Version | Rank/file switching | Mate trap check | Maximum White moves | Mean longest line |
| --- | --- | --- | ---: | ---: |
| Release 0.6.0 core | Off | Off | 47 | 21.985 |
| Current core | Off | On | **37** | **18.146** |
| Optional switching extension | On | Off | **31** | **16.773** |
| Experimental combination | On | On | 31 | 16.758 |

The adopted switching extension lowers the maximum by **6 White moves** and
the mean by **1.373** compared with the current core. This comparison includes
both enabling switching and omitting the mate trap check. With the mate trap
check off in both versions, switching lowers the maximum from **47 to 31**
and the mean by **5.212**.

When using the switching extension, rules 2.R0 and 2.F0 take priority on
their respective turns. An earlier policy that let White decline a qualifying
switch on any turn still had a 47-move maximum. See the
[switching adoption record](krk-half-optional-optimization.md).

The experimental combination keeps the extension's 31-move maximum and
slightly lowers its mean. Compared with the extension, it shortens the bound
in 1,656 starts, leaves 173,280 equal and raises it by one move in **232**.

The figures come from the retained [exhaustive measurements](krk-half-edge-push-2026-11-01.md).
The [integration record](krk-half-mate-trap-integration-2026-11-01.md) explains
how the current core reuses that evidence through source equivalence.
