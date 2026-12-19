"""Split starts by whether, at push start, Black's king is nearer an edge the push leads away from
(left or bottom edge in the board picture) than the edges at the push corner (right or top)."""
from collections import defaultdict
import chess
import common
from common import kp
import longest
starts, length, _ = common.solved()
stats = defaultdict(list)
for s in starts:
    st = s
    while True:
        label, (k, r, w, b) = longest.step(st)
        if label in ("2 already in opposition", "2 opposition"):
            push = w
            break
        if b is None:
            push = None
            break
        st = (k, r, b, w)
    if push is None:
        continue
    p2 = length[st] if label == "2 already in opposition" else length[st] - 1
    a, h = kp.view(st[2], push)
    far = min(a, h)            # distance to left/bottom edges (pushed away from them)
    near = min(7 - a, 7 - h)   # distance to right/top edges (towards the push corner)
    d = min(far, near)
    side = "away-side edge nearer" if far < near else ("corner-side edge nearer" if near < far else "tie")
    stats[(d, side)].append((p2, (7 - a) + (7 - h)))
for key in sorted(stats):
    v = stats[key]
    p = [x for x, _ in v]
    print(key, len(v), "max p2", max(p), "mean p2", round(sum(p) / len(p), 3),
          "mean files+ranks to push corner", round(sum(y for _, y in v) / len(v), 3))
