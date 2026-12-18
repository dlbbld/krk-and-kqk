"""Check the concrete chess claims of random-measure.md against the Lichess tablebase.

Conventions: Lichess dtm is in plies from the side to move's view.
  White to move, won:   dtm = +(2n-1)  ->  n White moves including the mate.
  Black to move, lost:  dtm = -2n      ->  n White moves still needed.
  A checkmated position has dtm null and checkmate=true -> 0 moves.
"""
import chess
import tb

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.append(s)


def white_value(fen):
    """White to move. Returns ('win', n) or ('draw', None) / ('loss', None)."""
    d = tb.probe(fen)
    if d["category"] == "win":
        return "win", tb.wmoves_white_to_move(d["dtm"])
    return d["category"], None


def black_value(fen):
    """Black to move. Returns ('lost', n remaining White moves) or (category, None)."""
    d = tb.probe(fen)
    if d.get("checkmate"):
        return "lost", 0
    if d["category"] == "loss":
        return "lost", tb.wmoves_black_to_move(d["dtm"])
    return d["category"], None


def first_moves(fen):
    """For a White-to-move start: per legal move (python-chess) its outcome via a child probe."""
    b = chess.Board(fen)
    parent = tb.probe(fen)
    lich = {m["uci"]: m for m in parent["moves"]}
    rows = []
    for mv in b.legal_moves:
        san = b.san(mv)
        b.push(mv)
        child = b.fen()
        cap_possible = any(b.is_capture(r) for r in b.legal_moves)
        b.pop()
        cat, n = black_value(child)
        # cross-check with the parent's move list
        m = lich[mv.uci()]
        if m.get("checkmate"):
            pn = 0
        elif m["category"] == "loss":
            pn = tb.wmoves_black_to_move(m["dtm"])
        else:
            pn = None
        assert pn == n, (san, pn, n)
        rows.append(dict(san=san, uci=mv.uci(), cat=cat, rem=n,
                         total=(None if n is None else 1 + n), cap=cap_possible, child=child))
    assert len(rows) == len(parent["moves"])
    return rows


def black_replies(fen):
    """Black to move: per legal reply, White-to-move value of the result."""
    b = chess.Board(fen)
    res = []
    for mv in b.legal_moves:
        san = b.san(mv)
        b.push(mv)
        f = b.fen()
        b.pop()
        cat, n = white_value(f)
        res.append(dict(san=san, cat=cat, n=n, fen=f))
    return res


def longest(replies):
    """Black's longest defences against perfect play: only meaningful if all replies lose."""
    if any(r["cat"] != "win" for r in replies):
        return None, [r for r in replies if r["cat"] != "win"]
    m = max(r["n"] for r in replies)
    return m, [r for r in replies if r["n"] == m]


def summarize(name, fen):
    say(f"\n=== {name}: {fen}")
    cat, n = white_value(fen)
    say(f"start: {cat}, DTM = {n} White moves")
    rows = first_moves(fen)
    say(f"legal moves: {len(rows)}")
    for r in sorted(rows, key=lambda r: (r['cat'] != 'lost', r['total'] or 99, r['san'])):
        say(f"  {r['san']:8s} -> {r['cat']:5s} total={r['total']}  black-capture-legal={r['cap']}")
    win = [r for r in rows if r["cat"] == "lost"]
    say(f"moves keeping the win: {len(win)}; keeping DTM {n}: {sum(r['total'] == n for r in win)}")
    return n, rows


def main():
    # calibration
    say("Calibration: 7k/8/6K1/8/8/8/8/1Q6 w (Qb8# mate in one): ",
        tb.probe("7k/8/6K1/8/8/8/8/1Q6 w - - 0 1")["dtm"], "plies ->",
        white_value("7k/8/6K1/8/8/8/8/1Q6 w - - 0 1"))

    # 1 KQK
    n, rows = summarize("KQK", "8/8/8/5k2/8/8/1Q6/K7 w - - 0 1")
    say("non-winning:", [r["san"] for r in rows if r["cat"] != "lost"])
    say("winning totals:", sorted({r["total"] for r in rows if r["cat"] == "lost"}))

    # 2 KRK
    n, rows = summarize("KRK", "8/8/8/8/8/3k4/2R5/1K6 w - - 0 1")
    say("allow immediate rook capture:", [r["san"] for r in rows if r["cap"]])
    say("non-winning:", [r["san"] for r in rows if r["cat"] != "lost"])
    say("winning with total 17:", [r["san"] for r in rows if r["cat"] == "lost" and r["total"] == 17])
    say("winning totals:", sorted(r["total"] for r in rows if r["cat"] == "lost"))

    # 3 KBNK
    n, rows = summarize("KBNK", "8/8/8/6B1/8/5k2/8/1K5N w - - 0 1")
    say("winning:", [r["san"] for r in rows if r["cat"] == "lost"])
    caps = [r["san"] for r in rows if r["cap"]]
    say("allow immediate capture:", caps)
    others = [r for r in rows if r["cat"] != "lost" and not r["cap"]]
    say(f"other non-winning moves ({len(others)}):")
    for r in others:
        b = chess.Board(r["child"])
        mv = b.parse_san("Kg2") if "Kg2" in [b.san(m) for m in b.legal_moves] else None
        if mv is None:
            say(f"  {r['san']}: Kg2 not legal!")
            continue
        b.push(mv)
        cat, _ = white_value(b.fen())
        say(f"  1.{r['san']} Kg2 -> White to move: {cat}")
    # 1.Ka1 Kg2 detail
    b = chess.Board("8/8/8/6B1/8/5k2/8/1K5N w - - 0 1")
    b.push_san("Ka1"); b.push_san("Kg2")
    say("1.Ka1 Kg2:", white_value(b.fen()))
    for mv in list(b.legal_moves):
        san = b.san(mv)
        b.push(mv)
        bk_caps = [b.san(x) for x in b.legal_moves if b.is_capture(x)]
        stay = bk_caps if mv.from_square != chess.H1 else bk_caps
        b.pop()
        if mv.from_square == chess.H1 or True:
            pass
        say(f"   2.{san}: black captures available {bk_caps}")
    # 1.Bh4 longest defence
    b = chess.Board("8/8/8/6B1/8/5k2/8/1K5N w - - 0 1")
    b.push_san("Bh4")
    rep = black_replies(b.fen())
    m, best = longest(rep)
    say("1.Bh4 Black replies:", sorted([(r['san'], r['n']) for r in rep], key=lambda x: -x[1]))
    say("1.Bh4 longest defence:", m, [r["san"] for r in best])
    b.push_san("Kg2")
    say("1.Bh4 Kg2 white moves:")
    for mv in list(b.legal_moves):
        san = b.san(mv)
        b.push(mv)
        cat, k = black_value(b.fen())
        b.pop()
        if san in ("Nf2", "Ng3"):
            say(f"   2.{san}: {cat} {k}")
    b.push_san("Ng3")
    rep = black_replies(b.fen())
    say("1.Bh4 Kg2 2.Ng3 replies:", [(r["san"], r["cat"], r["n"]) for r in rep])

    # 4 KBBK
    n, rows = summarize("KBBK", "8/8/8/8/1Bk5/8/8/K2B4 w - - 0 1")
    say("allow immediate capture:", len([r for r in rows if r["cap"]]), [r["san"] for r in rows if r["cap"]])
    say("winning:", sorted((r["san"], r["total"]) for r in rows if r["cat"] == "lost"))

    # 5 KRRK
    start = "8/8/8/8/3k4/8/8/KRR5 w - - 0 1"
    n, rows = summarize("KRRK", start)
    say("allow a capture:", [r["san"] for r in rows if r["cap"]])
    say("non-winning:", [r["san"] for r in rows if r["cat"] != "lost"])
    for san in ("Rc3", "Rc4+", "Rc5"):
        r = [x for x in rows if x["san"] == san][0]
        rep = black_replies(r["child"])
        m, best = longest(rep)
        say(f"1.{san}: Black longest {[x['san'] for x in best]} value {m} (White-to-move DTM after the reply); "
            f"total from start {1 + m}")

    # 6 KRRK-safe cycle
    say("\n=== KRRK-safe cycle 1.Rc8 Ke5 2.Rh8 Kd4 3.Rc8")
    b = chess.Board(start)
    seq = ["Rc8", "Ke5", "Rh8", "Kd4", "Rc8"]
    fens = []
    for i, san in enumerate(seq):
        if b.turn == chess.WHITE:
            mv = b.parse_san(san)
            b.push(mv)
            cat, k = black_value(b.fen())
            caps = [b.san(x) for x in b.legal_moves if b.is_capture(x)]
            say(f"  W {san}: result {cat}, remaining {k}; black captures legal: {caps}")
        else:
            rep = black_replies(b.fen())
            m, best = longest(rep)
            say(f"  B to move: longest value {m}: {[x['san'] for x in best]}; all: "
                f"{sorted((x['san'], x['n']) for x in rep)}")
            b.push_san(san)
        fens.append(b.board_fen() + (" w" if b.turn else " b"))
    say("  position after 3.Rc8 == after 1.Rc8:", fens[0] == fens[4], fens[0])

    with open(tb.HERE + "/verify_output.txt", "w") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
