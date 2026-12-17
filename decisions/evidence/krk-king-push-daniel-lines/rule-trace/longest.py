"""Longest method game from every start (ties broken by SAN of White's move, then Black's reply).
Records Black's king square and the number of phase-two White moves when the push begins."""
import json
from collections import defaultdict
import chess
import common
from common import kp

starts, length, _ = common.solved()
_next = {}


def san_pair(state, k, r, b):
    king, rook, black, push = state
    board = kp.position(king, rook, black)
    move = chess.Move(king, k) if k != king else chess.Move(rook, r)
    s1 = board.san(move)
    board.push(move)
    s2 = board.san(chess.Move(black, b)) if b is not None else ""
    return s1, s2


def step(state):
    """(label, chosen White move (k, r, push), Black reply or None for mate)."""
    if state in _next:
        return _next[state]
    king, rook, black, push = state
    label, permitted = kp.rule_moves(king, rook, black, push)
    available = kp.moves(king, rook, black)
    want = length[state] - 1
    cands = []
    for k, r, w in permitted:
        replies = available[(k, r)]
        if replies == []:
            if want == 0:
                cands.append((k, r, w, None))
            continue
        for b in replies:
            if length[(k, r, b, w)] == want:
                cands.append((k, r, w, b))
    assert cands, state
    if len(cands) > 1:
        cands.sort(key=lambda c: san_pair(state, c[0], c[1], c[3]))
    _next[state] = (label, cands[0])
    return _next[state]


def edge_distance(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return min(f, 7 - f, r, 7 - r)


def walk(start):
    state, total = start, length[start]
    while True:
        label, (k, r, w, b) = step(state)
        if label == "2 already in opposition":
            return state[2], length[state], total, "already"
        if label == "2 opposition":
            return state[2], length[state] - 1, total, "move"
        if b is None:
            return None, 0, total, "mate in phase one"
        state = (k, r, b, w)


if __name__ == "__main__":
    buckets = defaultdict(list)
    kinds = defaultdict(int)
    nopush = []
    corner_black = defaultdict(int)
    for s in starts:
        black_sq, p2, total, kind = walk(s)
        kinds[kind] += 1
        if black_sq is None:
            nopush.append(total)
            continue
        buckets[edge_distance(black_sq)].append((p2, total))
    out = []
    for d in sorted(buckets):
        v = buckets[d]
        p2 = [x for x, _ in v]
        row = {"edge_distance": d, "starts": len(v), "max_phase_two": max(p2),
               "mean_phase_two": round(sum(p2) / len(p2), 4), "max_total": max(t for _, t in v),
               "mean_total": round(sum(t for _, t in v) / len(v), 4),
               "phase_two_histogram": dict(sorted(__import__("collections").Counter(p2).items()))}
        out.append(row)
        print(row)
    print("push start kinds:", dict(kinds), "no push (mate in phase one):", len(nopush),
          "max total", max(nopush) if nopush else None)
    print("main line start:", walk(starts[0]) if False else None)
    st = chess.Board("8/8/8/8/8/8/2k5/K2R4 w - - 0 1")
    s0 = kp.state_of(st, None)
    print("Daniel start:", walk(s0), chess.square_name(walk(s0)[0]))
    json.dump({"buckets": out, "kinds": dict(kinds), "no_push": len(nopush)},
              open(common.HERE / "longest.json", "w"), indent=1)
