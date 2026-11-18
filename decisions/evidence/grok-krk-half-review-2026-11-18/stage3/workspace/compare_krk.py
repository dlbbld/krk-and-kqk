#!/usr/bin/env python3
"""Compare the frozen independent selector with krk_daniel --half.

The independent selector is imported and not modified. Author moves come from
Play::new, Play::moves and Play::advance through the separate query binary.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.setrecursionlimit(10000)

STAGE2_STARTS = 175168
STAGE2_SUM_L = 3178180
STAGE2_MAX_L = 37

import krk_half as k
import measure_krk as m

ROOT = Path(__file__).resolve().parent
QUERY = ROOT / "compare-harness" / "target" / "release" / "krk-half-compare"


def norm_author(label: str) -> str:
    head = label.split(" ", 1)[0]
    if "(" in head:
        base, rest = head.split("(", 1)
        return f"{base} step {rest.rstrip(')')}"
    return head


def sq(text: str) -> int:
    return (ord(text[0]) - 97) + (int(text[1]) - 1) * 8


class Author:
    def __init__(self, binary: Path) -> None:
        self.proc = subprocess.Popen(
            [str(binary)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        ready = self.proc.stdout.readline().strip()
        if ready != "READY":
            raise SystemExit(f"author query not ready: {ready!r}")
        self.move_cache: dict[tuple[int, int], tuple] = {}
        self.black_cache: dict[int, tuple[str, ...]] = {}
        self.queries = 0

    def _ask(self, text: str) -> str:
        assert self.proc.stdin is not None and self.proc.stdout is not None
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()
        self.queries += 1
        return self.proc.stdout.readline()

    def new(self, wk: int, rook: int, bk: int) -> tuple[int, str]:
        row = self._ask(f"N {wk} {rook} {bk}").rstrip("\n")
        if row.startswith("ERR"):
            raise SystemExit(row)
        ident, desc = row.split("\t", 1)
        return int(ident), desc

    def moves(self, ident: int, pos: int) -> tuple[tuple[str, str, str, int], ...]:
        key = (ident, pos)
        hit = self.move_cache.get(key)
        if hit is not None:
            return hit
        wk, bk, rook = m.unpack(pos)
        line = self._ask(f"M {ident} {wk} {rook} {bk}")
        if line.startswith("ERR"):
            raise SystemExit(line)
        rows = []
        while line.strip() != "END":
            if line.startswith("ERR"):
                raise SystemExit(line)
            uci, label, desc, next_id = line.rstrip("\n").split("\t")
            rows.append((uci, label, desc, int(next_id)))
            assert self.proc.stdout is not None
            line = self.proc.stdout.readline()
        rec = tuple(rows)
        self.move_cache[key] = rec
        return rec

    def black(self, pos: int) -> tuple[str, ...]:
        hit = self.black_cache.get(pos)
        if hit is not None:
            return hit
        wk, bk, rook = m.unpack(pos)
        row = self._ask(f"B {wk} {rook} {bk}").strip()
        if row.startswith("ERR"):
            raise SystemExit(row)
        rec = tuple() if row == "-" else tuple(row.split())
        self.black_cache[pos] = rec
        return rec

    def close(self) -> None:
        if self.proc.stdin is not None:
            self.proc.stdin.write("Q\n")
            self.proc.stdin.flush()
        self.proc.wait(timeout=5)


def independent_moves(pos: int, mem: k.Memory, cache: dict):
    key = (pos, mem.label())
    hit = cache.get(key)
    if hit is not None:
        return hit
    wk, bk, rook = m.unpack(pos)
    decision = k.select(k.make_krk(wk, bk, rook), mem)
    moves = []
    if decision.gap is None:
        for cand in decision.candidates:
            moves.append((cand.move.uci(), cand.rule, cand.memory_after, cand.memory_after.label()))
    moves.sort(key=lambda item: (item[0], item[1], item[3]))
    gaps = tuple((g.rule, g.detail, g.quotation) for g in ([decision.gap] if decision.gap else []) + list(decision.optional_gaps))
    rec = (tuple(moves), gaps)
    cache[key] = rec
    return rec


def white_dest(pos: int, uci: str) -> int | None:
    wk, bk, rook = m.unpack(pos)
    src, dst = sq(uci[:2]), sq(uci[2:])
    if src == wk:
        nwk, nrk = dst, rook
    elif src == rook:
        nwk, nrk = wk, dst
    else:
        return None
    if m.king_adj(nwk, bk) or len({nwk, bk, nrk}) < 3:
        return None
    return m.pack(nwk, bk, nrk)


def black_dest(pos: int, reply: str) -> int | None:
    wk, bk, rook = m.unpack(pos)
    src, dst = sq(reply[:2]), sq(reply[2:])
    if src != bk or dst == wk or m.king_adj(dst, wk):
        return None
    return m.pack(wk, dst, rook)


def fen_pieces(pos: int, side: str) -> str:
    wk, bk, rook = m.unpack(pos)
    return m.fen_of(wk, bk, rook, side, 0, 1)


def py_replies(pos: int) -> tuple[str, ...]:
    wk, bk, rook = m.unpack(pos)
    return tuple(sorted(m.sq_name(bk) + m.sq_name(dst) for dst in m.black_legal(wk, bk, rook)))


def main(argv: list[str]) -> int:
    limit = None
    if len(argv) > 1 and argv[1] == "sample":
        limit = int(argv[2]) if len(argv) > 2 else 20
    elif len(argv) > 1 and argv[1] != "full":
        raise SystemExit("use full or sample [n]")
    if not QUERY.is_file():
        raise SystemExit(f"missing query binary {QUERY}")

    started = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    harness_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    binary_hash = hashlib.sha256(QUERY.read_bytes()).hexdigest()
    if limit is None:
        out_dir = ROOT
        log_path = out_dir / "comparison_run.log"
        states_path = out_dir / "comparison-states.jsonl"
        summary_path = out_dir / "comparison-summary.json"
    else:
        out_dir = Path("/tmp/krk-compare-sample")
        out_dir.mkdir(parents=True, exist_ok=True)
        log_path = out_dir / "comparison_run.log"
        states_path = out_dir / "comparison-states.jsonl"
        summary_path = out_dir / "comparison-summary.json"
    log = log_path.open("w", encoding="utf-8")

    def emit(msg: str) -> None:
        print(msg, flush=True)
        log.write(msg + "\n")
        log.flush()

    command = (
        "PYTHONPATH="
        + str(ROOT)
        + " python3 -u "
        + str(Path(__file__).resolve())
        + (" full" if limit is None else f" sample {limit}")
    )
    emit(f"start {started}")
    emit(f"command {command}")
    emit(f"sha256 compare_krk.py {harness_hash}")
    emit(f"sha256 krk-half-compare {binary_hash}")
    emit(f"sha256 krk_half.py {hashlib.sha256((ROOT / 'krk_half.py').read_bytes()).hexdigest()}")

    author = Author(QUERY)
    ind_cache: dict = {}
    starts, info = m.enumerate_starts()
    if limit is not None:
        starts = starts[:limit]
    emit("enumeration " + json.dumps(info, sort_keys=True))
    emit(f"examining {len(starts)} starts")

    memo: dict[tuple, tuple] = {}
    ind_only_memo: dict[tuple, int | None] = {}
    auth_only_memo: dict[tuple, int | None] = {}
    visiting: set[tuple] = set()
    ind_visiting: set[tuple] = set()
    auth_visiting: set[tuple] = set()
    seen_white: set[tuple] = set()
    seen_black: set[tuple] = set()
    kinds = Counter()
    examples: list[dict] = []
    agreements = 0
    black_agreements = 0
    successor_pairs = 0
    recorded_successors = 0
    states_out = states_path.open("w", encoding="utf-8")

    def write_state(record: dict) -> None:
        nonlocal recorded_successors
        states_out.write(json.dumps(record, separators=(",", ":")) + "\n")
        recorded_successors += len(record.get("successors") or [])
        if record["mismatches"] and sum(1 for item in examples if item.get("mismatches")) < 40:
            examples.append(record)
        elif not record["mismatches"] and sum(1 for item in examples if not item.get("mismatches")) < 4 and record["side"] == "w":
            examples.append(record)

    def ind_only(pos: int, mem: k.Memory) -> int | None:
        key = (pos, mem.label())
        if key in ind_only_memo:
            return ind_only_memo[key]
        if key in ind_visiting:
            ind_only_memo[key] = None
            return None
        ind_visiting.add(key)
        moves, _gaps = independent_moves(pos, mem, ind_cache)
        best = 0
        ok = bool(moves)
        for uci, _rule, next_mem, _lab in moves:
            after = white_dest(pos, uci)
            if after is None:
                ok = False
                continue
            wk, bk, rook = m.unpack(after)
            replies = py_replies(after)
            gives = m.in_check(wk, bk, rook)
            if gives and not replies:
                best = max(best, 1)
                continue
            if not replies:
                ok = False
                continue
            local = 0
            local_ok = True
            for reply in replies:
                child = black_dest(after, reply)
                if child is None:
                    local_ok = False
                    continue
                _nwk, _nbk, nrook = m.unpack(child)
                if reply[2:] == m.sq_name(rook):
                    local_ok = False
                    continue
                sub = ind_only(child, next_mem)
                if sub is None:
                    local_ok = False
                else:
                    local = max(local, sub)
            if not local_ok:
                ok = False
            else:
                best = max(best, 1 + local)
        ind_visiting.remove(key)
        result = best if ok else None
        ind_only_memo[key] = result
        return result

    def auth_only(pos: int, auth_id: int) -> int | None:
        key = (pos, auth_id)
        if key in auth_only_memo:
            return auth_only_memo[key]
        if key in auth_visiting:
            auth_only_memo[key] = None
            return None
        auth_visiting.add(key)
        moves = author.moves(auth_id, pos)
        best = 0
        ok = bool(moves)
        for uci, _label, _desc, nid in moves:
            after = white_dest(pos, uci)
            if after is None:
                ok = False
                continue
            wk, bk, rook = m.unpack(after)
            replies = author.black(after)
            gives = m.in_check(wk, bk, rook)
            if gives and not replies:
                best = max(best, 1)
                continue
            if not replies:
                ok = False
                continue
            local = 0
            local_ok = True
            for reply in replies:
                if reply[2:] == m.sq_name(rook):
                    local_ok = False
                    continue
                child = black_dest(after, reply)
                if child is None:
                    local_ok = False
                    continue
                sub = auth_only(child, nid)
                if sub is None:
                    local_ok = False
                else:
                    local = max(local, sub)
            if not local_ok:
                ok = False
            else:
                best = max(best, 1 + local)
        auth_visiting.remove(key)
        result = best if ok else None
        auth_only_memo[key] = result
        return result

    def compare_tree(pos: int, mem: k.Memory, auth_id: int, auth_desc: str):
        nonlocal agreements, black_agreements, successor_pairs
        key = (pos, mem.label(), auth_id)
        hit = memo.get(key)
        if hit is not None:
            return hit
        if key in visiting:
            # The paired state is already on this path. Its candidate set was
            # compared on entry. This is a walk loop, not a second method.
            kinds["walk_loop"] += 1
            return (None, None, False)
        visiting.add(key)
        ind_moves, gaps = independent_moves(pos, mem, ind_cache)
        auth_moves = author.moves(auth_id, pos)
        ind_norm = tuple(sorted((uci, rule) for uci, rule, _mem, _lab in ind_moves))
        auth_norm = tuple(sorted((uci, norm_author(label)) for uci, label, _desc, _nid in auth_moves))
        mismatches = []
        if ind_norm != auth_norm:
            if {uci for uci, _rule in ind_norm} != {uci for uci, _rule in auth_norm}:
                mismatches.append("move_set")
            else:
                mismatches.append("rule")
        if gaps and ind_moves:
            mismatches.append("optional_gap")
        elif gaps and not ind_moves and auth_moves:
            mismatches.append("gap_vs_moves")
        elif gaps and not ind_moves and not auth_moves:
            mismatches.append("gap_vs_empty")
        elif not ind_moves and not auth_moves and not gaps:
            mismatches.append("both_empty_without_gap")
        ind_by = defaultdict(list)
        auth_by = defaultdict(list)
        for uci, rule, move_mem, lab in ind_moves:
            ind_by[uci].append((rule, move_mem, lab))
        for uci, label, desc, nid in auth_moves:
            auth_by[uci].append((norm_author(label), desc, nid, label))
        successors = []
        for uci in sorted(set(ind_by) | set(auth_by)):
            ind_opts = sorted(ind_by[uci], key=lambda item: item[0])
            auth_opts = sorted(auth_by[uci], key=lambda item: item[0])
            width = max(len(ind_opts), len(auth_opts))
            for index in range(width):
                ind_opt = ind_opts[index] if index < len(ind_opts) else None
                auth_opt = auth_opts[index] if index < len(auth_opts) else None
                successors.append(
                    {
                        "uci": uci,
                        "independent_rule": ind_opt[0] if ind_opt else None,
                        "author_rule": auth_opt[0] if auth_opt else None,
                        "author_label": auth_opt[3] if auth_opt else None,
                        "independent_next_memory": ind_opt[2] if ind_opt else None,
                        "author_next_memory": auth_opt[1] if auth_opt else None,
                    }
                )
        state_key = (fen_pieces(pos, "w"), mem.label(), auth_desc)
        if state_key not in seen_white:
            seen_white.add(state_key)
            if not mismatches:
                agreements += 1
            else:
                for kind in mismatches:
                    kinds[kind] += 1
            write_state(
                {
                    "fen": state_key[0],
                    "side": "w",
                    "independent_memory": mem.label(),
                    "author_memory": auth_desc,
                    "independent_candidates": [
                        {"uci": uci, "rule": rule, "next_memory": lab}
                        for uci, rule, _obj, lab in ind_moves
                    ],
                    "author_candidates": [
                        {
                            "uci": uci,
                            "rule": norm_author(label),
                            "author_label": label,
                            "next_memory": desc,
                        }
                        for uci, label, desc, _nid in auth_moves
                    ],
                    "successors": successors,
                    "independent_gaps": [
                        {"rule": rule, "detail": detail, "quotation": quote} for rule, detail, quote in gaps
                    ],
                    "matched": not mismatches,
                    "mismatches": mismatches,
                }
            )
        ind_best = 0
        auth_best = 0
        ind_ok = bool(ind_moves)
        auth_ok = bool(auth_moves)
        bad = bool(mismatches)
        for uci in sorted(set(ind_by) | set(auth_by)):
            ind_opts = sorted(ind_by[uci], key=lambda item: item[0])
            auth_opts = sorted(auth_by[uci], key=lambda item: item[0])
            width = max(len(ind_opts), len(auth_opts))
            for index in range(width):
                ind_opt = ind_opts[index] if index < len(ind_opts) else None
                auth_opt = auth_opts[index] if index < len(auth_opts) else None
                after = white_dest(pos, uci)
                if after is None:
                    bad = True
                    kinds["illegal_uci"] += 1
                    if ind_opt:
                        ind_ok = False
                    if auth_opt:
                        auth_ok = False
                    continue
                replies_i = py_replies(after)
                replies_a = author.black(after)
                reply_bad = list(replies_i) != list(replies_a)
                if reply_bad:
                    bad = True
                wk, bk, rook = m.unpack(after)
                ind_mem_label = ind_opt[2] if ind_opt else None
                auth_mem_label = auth_opt[1] if auth_opt else None
                black_key = (fen_pieces(after, "b"), ind_mem_label or "", auth_mem_label or "")
                reply_rows = []
                for reply in sorted(set(replies_i) | set(replies_a)):
                    reply_rows.append(
                        {
                            "uci": reply,
                            "in_independent": reply in replies_i,
                            "in_author": reply in replies_a,
                            "independent_next_memory": ind_mem_label,
                            "author_next_memory": auth_mem_label,
                        }
                    )
                black_mis = (["black_replies"] if reply_bad else []) + (
                    ["unpaired_candidate"] if ind_opt is None or auth_opt is None else []
                )
                if black_key not in seen_black:
                    seen_black.add(black_key)
                    if not black_mis:
                        black_agreements += 1
                    for kind in black_mis:
                        kinds[kind] += 1
                    write_state(
                        {
                            "fen": black_key[0],
                            "side": "b",
                            "independent_memory": ind_mem_label,
                            "author_memory": auth_mem_label,
                            "independent_replies": list(replies_i),
                            "author_replies": list(replies_a),
                            "successors": reply_rows,
                            "matched": not black_mis,
                            "mismatches": black_mis,
                        }
                    )
                gives = m.in_check(wk, bk, rook)
                if ind_opt is not None:
                    if gives and not replies_i:
                        ind_best = max(ind_best, 1)
                    elif not replies_i:
                        ind_ok = False
                    else:
                        local = 0
                        local_ok = True
                        for reply in replies_i:
                            if reply[2:] == m.sq_name(rook):
                                local_ok = False
                                continue
                            child = black_dest(after, reply)
                            if child is None:
                                local_ok = False
                                continue
                            if auth_opt is not None and reply in replies_a:
                                successor_pairs += 1
                                sub_i, sub_a, sub_bad = compare_tree(
                                    child, ind_opt[1], auth_opt[2], auth_opt[1]
                                )
                                bad = bad or sub_bad
                                if sub_i is None:
                                    local_ok = False
                                else:
                                    local = max(local, sub_i)
                                if sub_a is None:
                                    auth_ok = False
                                else:
                                    auth_best = max(auth_best, 1 + sub_a)
                            else:
                                sub_i = ind_only(child, ind_opt[1])
                                if sub_i is None:
                                    local_ok = False
                                else:
                                    local = max(local, sub_i)
                        if not local_ok:
                            ind_ok = False
                        else:
                            ind_best = max(ind_best, 1 + local)
                if auth_opt is not None and ind_opt is None:
                    if gives and not replies_a:
                        auth_best = max(auth_best, 1)
                    elif not replies_a:
                        auth_ok = False
                    else:
                        local = 0
                        local_ok = True
                        for reply in replies_a:
                            if reply[2:] == m.sq_name(rook):
                                local_ok = False
                                continue
                            child = black_dest(after, reply)
                            if child is None:
                                local_ok = False
                                continue
                            sub_a = auth_only(child, auth_opt[2])
                            if sub_a is None:
                                local_ok = False
                            else:
                                local = max(local, sub_a)
                        if not local_ok:
                            auth_ok = False
                        else:
                            auth_best = max(auth_best, 1 + local)
                elif auth_opt is not None and ind_opt is not None:
                    if gives and not replies_a:
                        auth_best = max(auth_best, 1)
                    elif not replies_a:
                        auth_ok = False
                    elif replies_a != replies_i:
                        local = 0
                        local_ok = True
                        for reply in replies_a:
                            if reply in replies_i:
                                continue
                            child = black_dest(after, reply)
                            if child is None or reply[2:] == m.sq_name(rook):
                                local_ok = False
                                continue
                            sub_a = auth_only(child, auth_opt[2])
                            if sub_a is None:
                                local_ok = False
                            else:
                                local = max(local, sub_a)
                        if not local_ok:
                            auth_ok = False
                        elif replies_a:
                            auth_best = max(auth_best, 1 + local)
        result = (ind_best if ind_ok else None, auth_best if auth_ok else None, bad)
        visiting.remove(key)
        memo[key] = result
        return result

    mismatch_starts = 0
    l_mismatch = 0
    sum_ind = 0
    sum_auth = 0
    max_ind = -1
    max_auth = -1
    ind_fail = 0
    auth_fail = 0
    both_defined = 0
    for index, pos in enumerate(starts):
        wk, bk, rook = m.unpack(pos)
        auth_id, auth_desc = author.new(wk, rook, bk)
        _ind_l, _auth_l, bad = compare_tree(pos, k.Memory(), auth_id, auth_desc)
        ind_l = ind_only(pos, k.Memory())
        auth_l = auth_only(pos, auth_id)
        if bad:
            mismatch_starts += 1
        if ind_l is None:
            ind_fail += 1
        else:
            sum_ind += ind_l
            max_ind = max(max_ind, ind_l)
        if auth_l is None:
            auth_fail += 1
        else:
            sum_auth += auth_l
            max_auth = max(max_auth, auth_l)
        if ind_l is not None and auth_l is not None:
            both_defined += 1
            if ind_l != auth_l:
                l_mismatch += 1
                kinds["L"] += 1
        if index % 2000 == 0 or index + 1 == len(starts):
            emit(
                f"progress {index + 1}/{len(starts)} mismatch_starts {mismatch_starts} "
                f"Ldiff {l_mismatch} white {len(seen_white)} black {len(seen_black)} "
                f"sec {time.perf_counter() - t0:.1f}"
            )

    states_out.close()
    author.close()
    ended = datetime.now(timezone.utc).isoformat()
    n = len(starts)
    summary = {
        "started": started,
        "ended": ended,
        "elapsed_sec": round(time.perf_counter() - t0, 3),
        "command": command,
        "harness_sha256": harness_hash,
        "query_binary_sha256": binary_hash,
        "independent_selector_sha256": hashlib.sha256((ROOT / "krk_half.py").read_bytes()).hexdigest(),
        "starts": n,
        "enumeration": info,
        "paired_white_states": len(seen_white),
        "paired_black_states": len(seen_black),
        "white_candidate_sets_compared": len(seen_white),
        "black_reply_sets_compared": len(seen_black),
        "successor_memories_compared": recorded_successors,
        "paired_continuation_edges": successor_pairs,
        "white_states_matched": agreements,
        "black_states_matched": black_agreements,
        "mismatch_kinds": dict(sorted(kinds.items())),
        "mismatch_kind_meaning": "counts are unique paired states, except L (one per start whose lengths differ), illegal_uci (edges) and walk_loop (a paired state re-entered on the current path; not a method difference)",
        "independent_L_matches_stage2": bool(
            limit is None and ind_fail == 0 and sum_ind == STAGE2_SUM_L and max_ind == STAGE2_MAX_L and n == STAGE2_STARTS
        ),
        "stage2_reference": {"starts": STAGE2_STARTS, "sum_L": STAGE2_SUM_L, "max_L": STAGE2_MAX_L},
        "starts_with_any_mismatch": mismatch_starts,
        "independent_L_defined": n - ind_fail,
        "author_L_defined": n - auth_fail,
        "L_compared_starts": both_defined,
        "L_mismatches": l_mismatch,
        "max_L_independent": None if ind_fail else max_ind,
        "mean_L_independent": None if ind_fail or n == ind_fail else sum_ind / (n - ind_fail),
        "max_L_author": None if auth_fail else max_auth,
        "mean_L_author": None if auth_fail or n == auth_fail else sum_auth / (n - auth_fail),
        "sum_L_independent": sum_ind,
        "sum_L_author": sum_auth,
        "author_queries": author.queries,
        "examples": examples,
        "scope": "every legal White-to-move KRK start" if limit is None else f"first {n} enumerated starts only",
        "complete_domain": limit is None,
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    emit(f"end {ended}")
    emit(
        f"white {len(seen_white)} black {len(seen_black)} mismatch_starts {mismatch_starts} "
        f"Ldiff {l_mismatch} kinds {dict(kinds)}"
    )
    emit(
        f"L ind max {max_ind} sum {sum_ind} fail {ind_fail}; "
        f"auth max {max_auth} sum {sum_auth} fail {auth_fail}"
    )
    emit("EXIT 0")
    log.close()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv))
    except SystemExit:
        raise
    except Exception:
        import traceback

        traceback.print_exc()
        raise SystemExit(1)
