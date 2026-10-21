"""Compare the frozen selector with the author's quarter-board graph.

The harness imports kqk.select and does not modify it. It does not replace
the stage-2 measurement. Author memory is mapped to an equivalent frozen
state: Proceed(0) is a fresh scan, Proceed(n) is a scan from phase n, Z4
carries the named corner, and B1, R1, L1, M, AfterB2, and AfterR1 are the
same continuations. original_corner is compared only for Z4. A mating edge
has no child node on either side.
"""

import json
import sys
import time
from collections import Counter, deque

sys.path.insert(0, r"C:\temp\grok-kqk-quarter")
import kqk

GRAPH = r"C:\temp\kqk-quarter-author-2026-10-21\author-graph.tsv"
REPORT = r"C:\temp\grok-kqk-quarter\compare-report.json"
SUMMARY = r"C:\temp\grok-kqk-quarter\measure-summary.json"
PROGRESS = r"C:\Users\danie\AppData\Local\Temp\kqk-compare-progress.txt"

INDEPENDENT_RULES = {
    "A1": 131720,
    "B1": 360968,
    "B2": 1032,
    "B3": 744,
    "L1": 3664,
    "L2": 4128,
    "L3": 12224,
    "M1": 12848,
    "M2": 72,
    "R1": 10504,
    "R2": 54216,
    "R3": 44912,
    "R4": 2352,
    "Z1": 784,
    "Z2": 440,
    "Z3": 16,
    "Z4": 32,
}

WATCH = {
    "1Q5K/8/8/2k5/8/8/8/8 w - - 0 1",
    "8/8/8/8/4k3/8/8/K5Q1 w - - 0 1",
}

EXAMPLE_LIMIT = 6
FILES = "abcdefgh"


def log(text):
    line = f"{time.strftime('%H:%M:%S')} {text}"
    print(line, flush=True)
    with open(PROGRESS, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def sq_name(index):
    return FILES[index % 8] + str(index // 8 + 1)


def parse_mem(text):
    marker = text.find("next: ")
    if marker < 0:
        raise ValueError(text)
    rest = text[marker + 6 :]
    if rest.startswith("Proceed("):
        phase = int(rest[8 : rest.index(")")])
        return f"Proceed({phase})"
    if rest.startswith("Z4"):
        corner = int(rest.split("corner:")[1].split("}")[0].strip())
        return "Z4:" + sq_name(corner)
    return rest.split()[0].rstrip("})")


def mem_to_state(mem):
    if mem == "Proceed(0)":
        return {"original_corner": None, "next": None}
    if mem.startswith("Proceed("):
        phase = int(mem[8:-1])
        return {"original_corner": None, "next": {"op": "scan", "phase": phase}}
    if mem.startswith("Z4:"):
        return {"original_corner": mem[3:], "next": {"op": "rule", "rule": "Z4"}}
    table = {
        "B1": {"op": "rule", "rule": "B1"},
        "R1": {"op": "rule", "rule": "R1"},
        "L1": {"op": "rule", "rule": "L1"},
        "M": {"op": "rule", "rule": "M1"},
        "AfterB2": {"op": "after_B2"},
        "AfterR1": {"op": "after_R1"},
    }
    if mem == "Done":
        return None
    return {"original_corner": None, "next": dict(table[mem])}


def succ_key(state):
    nxt = state.get("next")
    if not nxt:
        return "Done"
    op = nxt["op"]
    if op == "scan":
        phase = nxt["phase"]
        return "Proceed(0)" if phase == 0 else f"Proceed({phase})"
    if op == "rule":
        rule = nxt["rule"]
        if rule == "Z4":
            return "Z4:" + state["original_corner"]
        if rule == "M1":
            return "M"
        return rule
    if op == "after_B2":
        return "AfterB2"
    if op == "after_R1":
        return "AfterR1"
    raise ValueError(state)


def clone_state(state):
    nxt = state.get("next")
    return {
        "original_corner": state.get("original_corner"),
        "next": None if nxt is None else dict(nxt),
    }


def black_uci(pos, dest):
    return kqk.name(pos.black) + kqk.name(dest)


def our_parts(pos, state):
    decision = kqk.select(pos, state)
    parts = []
    rules = set()
    for cand in decision.candidates:
        rules.add(cand.rule)
        after = kqk.apply_move(pos, cand.move)
        dests = kqk.black_destinations(after)
        blacks = tuple(sorted(black_uci(after, dest) for dest in dests))
        noncapture = [dest for dest in dests if dest != after.queen]
        if not dests and kqk.is_checkmate(after):
            kind = "MATE"
        elif not dests and kqk.is_stalemate(after):
            kind = "STALE"
        elif dests and not noncapture:
            kind = "CAPTURE"
        else:
            kind = succ_key(cand.state)
        parts.append((cand.uci, cand.rule, kind, blacks, clone_state(cand.state), cand.move))
    parts.sort(key=lambda item: item[0])
    return parts, len(rules) > 1


def author_parts(info):
    parts = []
    for uci in sorted(info):
        item = info[uci]
        blacks = tuple(sorted(item["blacks"]))
        succs = item["succs"]
        if item["mates"] and not item["blacks"] and not succs:
            kind = "MATE"
        elif item["captures"] and not succs and not item["mates"]:
            kind = "CAPTURE"
        elif succs and not item["mates"] and len(succs) == 1:
            kind = next(iter(succs))
        else:
            kind = "MIX:" + ",".join(sorted(succs)) + f":m{item['mates']}:c{item['captures']}"
        parts.append((uci, item["rule"], kind, blacks))
    return parts


def sig_text(parts):
    return ";".join(f"{uci}|{rule}|{kind}|{','.join(blacks)}" for uci, rule, kind, blacks, *_rest in parts)


def add_example(bucket, row):
    if len(bucket) < EXAMPLE_LIMIT:
        bucket.append(row)


def author_finish(pos):
    """Author final_squares, read from geometry.rs. Not used to select moves."""
    cage = kqk.find_cage(pos)
    if cage is None or cage.size <= 6 or not kqk.queen_safe(pos):
        return None
    replies = kqk.black_destinations(pos)
    if len(replies) != 1:
        return None
    other = replies[0]
    if abs(other[0] - pos.black[0]) + abs(other[1] - pos.black[1]) != 1:
        return None
    if other == pos.queen:
        return None
    parked = kqk.Position(pos.white, pos.queen, other)
    back = kqk.black_destinations(parked)
    if back != [pos.black]:
        return None
    partner = other
    if pos.black in kqk.CORNER_NAME:
        corner_sq = pos.black
        edge_sq = partner
    elif partner in kqk.CORNER_NAME:
        corner_sq = partner
        edge_sq = pos.black
    else:
        return None
    file, rank = corner_sq
    df = 1 if file == 0 else -1
    dr = 1 if rank == 0 else -1

    def at(file_steps, rank_steps):
        return (file + df * file_steps, rank + dr * rank_steps)

    along_rank = corner_sq[1] == edge_sq[1]
    if along_rank:
        return at(3, 1), at(1, 2), at(1, 1)
    return at(1, 3), at(2, 1), at(1, 1)


def our_finish(pos):
    fin = kqk.final_info(pos)
    if fin is None:
        return None
    return fin.lock, fin.support, fin.mate


def named(triple):
    if triple is None:
        return None
    return [kqk.name(sq) for sq in triple]


def finish_scan(reached):
    only_ours = []
    only_author = []
    square_diff = []
    counts = Counter()
    for w in range(64):
        white = (w % 8, w // 8)
        for q in range(64):
            if q == w:
                continue
            queen = (q % 8, q // 8)
            for b in range(64):
                if b == w or b == q:
                    continue
                black = (b % 8, b // 8)
                if kqk.chebyshev(white, black) <= 1:
                    continue
                pos = kqk.Position(white, queen, black)
                if kqk.black_in_check(pos):
                    continue
                try:
                    ours = our_finish(pos)
                    theirs = author_finish(pos)
                except RuntimeError as exc:
                    counts["cage_exception"] += 1
                    add_example(only_ours, {"fen": pos.fen(), "error": str(exc)})
                    continue
                fen = pos.fen()
                on_graph = fen in reached
                if ours is None and theirs is None:
                    counts["neither"] += 1
                elif ours is not None and theirs is None:
                    counts["only_independent"] += 1
                    if on_graph:
                        counts["reached_only_independent"] += 1
                    add_example(only_ours, {"fen": fen, "independent": named(ours), "reached": on_graph})
                elif ours is None and theirs is not None:
                    counts["only_author"] += 1
                    if on_graph:
                        counts["reached_only_author"] += 1
                    add_example(only_author, {"fen": fen, "author": named(theirs), "reached": on_graph})
                elif ours != theirs:
                    counts["both_different_squares"] += 1
                    if on_graph:
                        counts["reached_different_squares"] += 1
                    add_example(
                        square_diff,
                        {
                            "fen": fen,
                            "independent": named(ours),
                            "author": named(theirs),
                            "reached": on_graph,
                        },
                    )
                else:
                    counts["both_same"] += 1
                    if on_graph:
                        counts["reached_both_same"] += 1
    counts["legal_starts"] = sum(counts[key] for key in ("neither", "only_independent", "only_author", "both_different_squares", "both_same"))
    return {
        "counts": dict(counts),
        "only_independent": only_ours,
        "only_author": only_author,
        "different_squares": square_diff,
    }


def load_nodes():
    nodes = []
    build = None
    method = None
    kinds = Counter()
    roots = 0
    failed = 0
    done = 0
    proceed0_nonroot = 0
    histogram = Counter()
    root_sum = 0
    watched = {}
    with open(GRAPH, encoding="utf-8") as handle:
        for line in handle:
            fields = line.rstrip("\n").split("\t")
            if fields[0] == "source":
                build = fields[1]
                continue
            if fields[0] == "method":
                method = fields[1]
                continue
            if fields[0] != "node":
                continue
            index = int(fields[1])
            if index != len(nodes):
                raise RuntimeError(f"node index {index} != {len(nodes)}")
            root = fields[2] == "1"
            fail = fields[3] == "1"
            value = None if fields[4] == "-" else int(fields[4])
            fen = fields[5]
            mem = parse_mem(fields[6])
            nodes.append((fen, mem, value, root, fail))
            kind = mem.split(":")[0]
            kinds[kind] += 1
            if fail:
                failed += 1
            if mem == "Done":
                done += 1
            if mem == "Proceed(0)" and not root:
                proceed0_nonroot += 1
            if root:
                roots += 1
                root_sum += value
                histogram[value] += 1
                if fen in WATCH:
                    watched[fen] = value
    return {
        "build": build,
        "method": method,
        "nodes": nodes,
        "kinds": dict(kinds),
        "roots": roots,
        "failed": failed,
        "done": done,
        "proceed0_nonroot": proceed0_nonroot,
        "histogram": {str(key): histogram[key] for key in sorted(histogram)},
        "root_sum": root_sum,
        "watched": watched,
    }


def compare_graph(loaded):
    nodes = loaded["nodes"]
    counts = Counter()
    examples = {
        "move_set": [],
        "rule": [],
        "successor": [],
        "black_replies": [],
        "exception": [],
        "illegal": [],
        "mixed_rule": [],
        "child_memory": [],
    }
    rule_choices = Counter()
    sigs = {}
    reached = set()
    flushed = set()
    current = None
    acc = None

    def flush(index, acc):
        if index is None or index in flushed:
            return
        flushed.add(index)
        fen, mem, _value, _root, fail = nodes[index]
        reached.add(fen)
        state = mem_to_state(mem)
        if state is None:
            counts["done_nodes_skipped"] += 1
            add_example(examples["exception"], {"fen": fen, "memory": mem, "error": "Done node"})
            return
        try:
            pos, side = kqk.parse_fen(fen)
            if side != "w":
                raise ValueError(side)
            if pos.fen() != fen:
                counts["fen_roundtrip_mismatch"] += 1
                if counts["fen_roundtrip_mismatch"] <= EXAMPLE_LIMIT:
                    add_example(examples["exception"], {"fen": fen, "roundtrip": pos.fen(), "error": "fen roundtrip"})
            ours, mixed = our_parts(pos, state)
        except Exception as exc:
            counts["exception"] += 1
            add_example(examples["exception"], {"fen": fen, "memory": mem, "error": str(exc)})
            return
        if mixed:
            counts["mixed_rule"] += 1
            add_example(examples["mixed_rule"], {"fen": fen, "memory": mem})
        legal = {move.uci for move in kqk.legal_white_moves(pos)}
        authored = author_parts(acc)
        for uci, rule, _kind, _blacks in authored:
            rule_choices[rule] += 1
            if uci not in legal:
                counts["illegal_author"] += 1
                add_example(examples["illegal"], {"fen": fen, "memory": mem, "uci": uci, "side": "author"})
        for uci, _rule, kind, _blacks, _state, _move in ours:
            if uci not in legal:
                counts["illegal_independent"] += 1
                add_example(examples["illegal"], {"fen": fen, "memory": mem, "uci": uci, "side": "independent"})
            if kind == "MATE":
                counts["independent_mate_choices"] += 1
        for _uci, _rule, kind, _blacks in authored:
            if kind == "MATE":
                counts["author_mate_choices"] += 1
        our_map = {item[0]: item for item in ours}
        author_map = {item[0]: item for item in authored}
        same_moves = set(our_map) == set(author_map)
        rule_diff = []
        succ_diff = []
        black_diff = []
        child_mix = []
        for uci, item in acc.items():
            if len(item["succs"]) > 1:
                child_mix.append(uci)
        if child_mix:
            counts["child_memory"] += 1
            add_example(examples["child_memory"], {"fen": fen, "memory": mem, "uci": child_mix})
        if not same_moves:
            counts["move_set"] += 1
            add_example(
                examples["move_set"],
                {
                    "fen": fen,
                    "memory": mem,
                    "independent": [item[0] + "/" + item[1] for item in ours],
                    "author": [item[0] + "/" + item[1] for item in authored],
                },
            )
        for uci in set(our_map) & set(author_map):
            left = our_map[uci]
            right = author_map[uci]
            if left[1] != right[1]:
                rule_diff.append(f"{uci} {left[1]} vs {right[1]}")
            if left[2] != right[2]:
                succ_diff.append(f"{uci} {left[2]} vs {right[2]}")
            if left[3] != right[3]:
                black_diff.append(uci)
        if rule_diff:
            counts["rule"] += 1
            add_example(examples["rule"], {"fen": fen, "memory": mem, "detail": rule_diff[:8]})
        if succ_diff:
            counts["successor"] += 1
            add_example(examples["successor"], {"fen": fen, "memory": mem, "detail": succ_diff[:8]})
        if black_diff:
            counts["black_replies"] += 1
            shown = []
            for uci in black_diff[:4]:
                shown.append(
                    {
                        "uci": uci,
                        "independent": list(our_map[uci][3]),
                        "author": list(author_map[uci][3]),
                    }
                )
            add_example(examples["black_replies"], {"fen": fen, "memory": mem, "detail": shown})
        if same_moves and not rule_diff and not succ_diff and not black_diff:
            counts["equal"] += 1
        counts["compared"] += 1
        if fail:
            counts["compared_failed"] += 1
        key = (fen, mem)
        if key in sigs:
            counts["duplicate_author_key"] += 1
            add_example(examples["exception"], {"fen": fen, "memory": mem, "error": "duplicate author key"})
        sigs[key] = sig_text(ours)
        if len(sigs) % 25000 == 0:
            log(f"compared {len(sigs)} equal {counts['equal']} move {counts['move_set']} rule {counts['rule']} succ {counts['successor']} black {counts['black_replies']}")

    with open(GRAPH, encoding="utf-8") as handle:
        for line in handle:
            fields = line.rstrip("\n").split("\t")
            if fields[0] != "edge":
                if current is not None and fields[0] == "node" and int(fields[1]) != current:
                    flush(current, acc)
                    current = None
                continue
            index = int(fields[1])
            if index != current:
                if current is not None:
                    flush(current, acc)
                current = index
                acc = {}
            uci = fields[3]
            black = fields[4]
            target = fields[5]
            rule = fields[6].split()[0]
            item = acc.get(uci)
            if item is None:
                item = {"rule": rule, "blacks": set(), "succs": set(), "mates": 0, "captures": 0, "rules": {rule}}
                acc[uci] = item
            elif rule not in item["rules"]:
                item["rules"].add(rule)
                counts["author_uci_two_rules"] += 1
            if black == "-":
                item["mates"] += 1
            else:
                item["blacks"].add(black)
                if target == "-":
                    item["captures"] += 1
            if target != "-":
                child = nodes[int(target)]
                item["succs"].add(child[1])
        if current is not None:
            flush(current, acc)
    for index in range(len(nodes)):
        if index not in flushed:
            flush(index, {})
            counts["nodes_without_edges"] += 1
    return {
        "counts": dict(counts),
        "examples": examples,
        "rule_choices": dict(rule_choices),
        "sigs": sigs,
        "reached": reached,
    }


def raw_id(pos, state):
    white = pos.white[0] + 8 * pos.white[1]
    queen = pos.queen[0] + 8 * pos.queen[1]
    black = pos.black[0] + 8 * pos.black[1]
    pack = white | (queen << 6) | (black << 12)
    nxt = state.get("next")
    if not nxt:
        tag = "Proceed(0)"
    else:
        tag = succ_key(state)
        if tag == "Done":
            tag = "Proceed(0)"
    corner = state.get("original_corner") or ""
    return pack, corner, tag


def walk_ours(sigs):
    counts = Counter()
    dup_rules = Counter()
    examples = {"missing_author": [], "corner_changes": [], "done_enqueued": [], "exception": []}
    seen = set()
    norms = set()
    queue = deque()

    def enqueue(pos, state, is_start):
        ident = raw_id(pos, state)
        if ident in seen:
            return
        seen.add(ident)
        queue.append((pos, state, is_start))

    for w in range(64):
        white = (w % 8, w // 8)
        for q in range(64):
            if q == w:
                continue
            queen = (q % 8, q // 8)
            for b in range(64):
                if b == w or b == q:
                    continue
                black = (b % 8, b // 8)
                if kqk.chebyshev(white, black) <= 1:
                    continue
                pos = kqk.Position(white, queen, black)
                if kqk.black_in_check(pos):
                    continue
                enqueue(pos, kqk.empty_state(), True)
    while queue:
        pos, state, is_start = queue.popleft()
        counts["raw"] += 1
        fen = pos.fen()
        mem = "Proceed(0)" if is_start and state.get("next") is None else succ_key(state)
        if mem == "Done":
            mem = "Proceed(0)"
        duplicate = (fen, mem) in norms
        norms.add((fen, mem))
        corner = state.get("original_corner")
        if corner and not mem.startswith("Z4:"):
            counts["corner_carrying"] += 1
        try:
            parts, _mixed = our_parts(pos, state)
        except Exception as exc:
            counts["exception"] += 1
            add_example(examples["exception"], {"fen": fen, "memory": mem, "corner": corner, "error": str(exc)})
            continue
        key = (fen, mem)
        authored = sigs.get(key)
        text = sig_text(parts)
        if authored is None:
            counts["missing_author"] += 1
            add_example(examples["missing_author"], {"fen": fen, "memory": mem, "corner": corner, "sig": text[:300]})
        elif text != authored:
            counts["signature_diff"] += 1
            if corner and not mem.startswith("Z4:"):
                counts["corner_changes"] += 1
                add_example(
                    examples["corner_changes"],
                    {
                        "fen": fen,
                        "memory": mem,
                        "corner": corner,
                        "independent": text[:300],
                        "author": None if authored is None else authored[:300],
                    },
                )
        if duplicate:
            counts["duplicate_raw"] += 1
            for _uci, rule, _kind, _blacks, _child, _move in parts:
                dup_rules[rule] += 1
        for _uci, _rule, kind, blacks, child, move in parts:
            if kind in ("MATE", "STALE", "CAPTURE"):
                continue
            after = kqk.apply_move(pos, move)
            for dest_name in blacks:
                dest = kqk.parse_sq(dest_name[2:])
                if dest == after.queen:
                    continue
                nxt = kqk.apply_black(after, dest)
                if nxt is None:
                    continue
                if child.get("next") is None:
                    counts["done_enqueued"] += 1
                    add_example(examples["done_enqueued"], {"fen": fen, "uci": move.uci, "child": nxt.fen()})
                    continue
                enqueue(nxt, child, False)
        if counts["raw"] % 25000 == 0:
            log(
                f"walk raw {counts['raw']} norm {len(norms)} missing {counts['missing_author']} "
                f"sig {counts['signature_diff']} corner_carry {counts['corner_carrying']}"
            )
    author_keys = set(sigs)
    missing_author_keys = author_keys - norms
    counts["norm"] = len(norms)
    counts["author_keys"] = len(author_keys)
    counts["author_not_reached"] = len(missing_author_keys)
    return {
        "counts": dict(counts),
        "duplicate_rules": dict(dup_rules),
        "examples": examples,
        "author_not_reached": [list(item) for item in list(missing_author_keys)[:EXAMPLE_LIMIT]],
    }


def main():
    started = time.perf_counter()
    open(PROGRESS, "w", encoding="utf-8").close()
    log("load nodes")
    loaded = load_nodes()
    log(f"nodes {len(loaded['nodes'])} roots {loaded['roots']} sum {loaded['root_sum']}")
    log("compare edges")
    compared = compare_graph(loaded)
    log(f"compare done {compared['counts']}")
    log("final-cage predicate on legal starts")
    finish = finish_scan(compared["reached"])
    log(f"finish {finish['counts']}")
    log("walk independent states")
    walked = walk_ours(compared["sigs"])
    log(f"walk {walked['counts']}")
    with open(SUMMARY, encoding="utf-8") as handle:
        summary = json.load(handle)
    report = {
        "build": loaded["build"],
        "method": loaded["method"],
        "author_nodes": len(loaded["nodes"]),
        "author_roots": loaded["roots"],
        "author_failed_nodes": loaded["failed"],
        "author_done_nodes": loaded["done"],
        "author_proceed0_nonroot": loaded["proceed0_nonroot"],
        "author_root_sum_L": loaded["root_sum"],
        "author_histogram": loaded["histogram"],
        "independent_histogram": summary["histogram"],
        "histogram_equal": loaded["histogram"] == summary["histogram"],
        "independent_sum_L": summary["sum_L"],
        "sum_equal": loaded["root_sum"] == summary["sum_L"],
        "independent_nodes": summary["nodes"],
        "watched_author_L": loaded["watched"],
        "memory_kinds": loaded["kinds"],
        "compare_counts": compared["counts"],
        "examples": compared["examples"],
        "author_rule_choices": compared["rule_choices"],
        "independent_rule_choices": INDEPENDENT_RULES,
        "rule_tallies_equal": compared["rule_choices"] == INDEPENDENT_RULES,
        "finish": finish,
        "walk": walked,
        "elapsed_s": round(time.perf_counter() - started, 2),
    }
    with open(REPORT, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    log(f"wrote {REPORT} in {report['elapsed_s']}s")


if __name__ == "__main__":
    main()
