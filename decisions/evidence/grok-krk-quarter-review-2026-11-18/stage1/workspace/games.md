# Sample games

Five games from `krk_quarter.py`. They were chosen to cross phase changes, a corner, an edge, a tied rule, the invalid-cage stalemate task, and a longer defence. They are not a sample of every legal start, and they do not establish the method's 50-White-move claim.

White's presentation choice, in every game, is the first candidate in UCI order. The program still returns every candidate the selected rule allows. Where a move below lists several candidates, any of them was allowed.

Black's replies are chosen by a driver policy, not by the method. Games 1, 2, 3, and 5 use the adversarial policy: if capturing the rook is legal, play the capture with the smaller UCI string; otherwise maximise the Black king's distance to the nearest corner, then its distance from the White king, then the greater UCI string. Game 4 uses the edge policy: a legal capture of the rook is preferred; otherwise minimise distance to the nearest corner, then the smaller UCI string. In game 4 no capture of the rook was legal, so every Black reply is a step toward a corner.

The halfmove clock starts at zero, as the instructions assume for the starting position. Chess result and instruction compliance are stated separately for each game. Compliance here means this line only: no instruction-gap, deep-red continuation, exit mismatch, failed mate claim, or starred rule with several moves. Open wording points in `reading.md` remain open. These lines did not hit them.

Regenerate the same five lines with `python3 krk_quarter.py --games`.

## Game 1. Corner file opposition, rook not adjacent to the edge

Start: `8/8/8/3R4/8/K7/8/k7 w - - 0 1`. White king a3, white rook d5, black king a1.

Already connected is false, so phase one is entered. Black stands on a1 and the kings are in file opposition, so rule 1.1 starts the corner mating task, branch A. The rook on d5 is not on the a-file and not on the b-file, so the task's immediate rank mate is the instruction. This is the one-move form of the stalemate-prevention task: the invalid-cage stalemate is what the task is there to avoid, and the played move is the mate the task names.

Black's policy is the adversarial policy. The move is checkmate, so Black has no reply.

Chess result: checkmate by 1.1/A-immediate Rd1# on White move 1.

Instruction compliance for this line: The mating move matches its own 'that is mate' sentence. No instruction-gap, deep-red, exit mismatch, mate-claim failure, or starred multiplicity in this line.

| # | FEN before | Remembered state | Rule | Move | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/3R4/8/K7/8/k7 w - - 0 1` | mode=start | 1.1/A-immediate | Rd1# (d5d1) | — |

Position notes:

- Before move 1: connected=False; opposition=True; black_corner=True; cage=none; target=False. Continuation stored: mode=stop, phase=1, invoker=1.1.

## Game 2. Corner rank opposition, rook on the adjacent rank

Start: `8/8/8/8/8/8/1R6/k1K5 w - - 0 1`. White king c1, white rook b2, black king a1.

The kings and rook start connected, and the only cage is the invalid 2×2 block on a1, so phase one is skipped and phase two is entered. Rule 2.1 starts the corner mating task, branch B, because the kings share the first rank in opposition and Black is in the corner. The rook on b2 is on the rank next to that edge, so the three-move manoeuvre applies. The manoeuvre keeps its own steps even though the position after the first Black reply is a one-file cage. Phases are not re-entered in the middle of the manoeuvre.

Black's policy is the adversarial policy. After each of the first two White moves Black had one legal move, which is what the corner-task note claims for the three-move form. The policy therefore had nothing to choose.

Chess result: checkmate by 2.1/B3 Ra3# on White move 3.

Instruction compliance for this line: The mating move matches its own 'that is mate' sentence. No instruction-gap, deep-red, exit mismatch, mate-claim failure, or starred multiplicity in this line.

| # | FEN before | Remembered state | Rule | Move | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` | mode=start | 2.1/B1 | Rb3 (b2b3) | Ka2 (a1a2) |
| 2 | `8/8/8/8/8/1R6/k7/2K5 w - - 2 2` | mode=manoeuvre, phase=2, manoeuvre=corner, step=2, track=B, invoker=2.1, three_move=yes | 2.1/B2 | Rc3 (b3c3) | Ka1 (a2a1) |
| 3 | `8/8/8/8/8/2R5/8/k1K5 w - - 4 3` | mode=manoeuvre, phase=2, manoeuvre=corner, step=3, track=B, invoker=2.1, three_move=yes | 2.1/B3 | Ra3# (c3a3) | — |

Position notes:

- Before move 1: connected=True; opposition=True; black_corner=True; cage=invalid corner=a1 size=4 2x2; target=False. Continuation stored: mode=manoeuvre, phase=2, manoeuvre=corner, step=2, track=B, invoker=2.1, three_move=yes.
- Before move 2: connected=False; opposition=False; black_corner=False; cage=one-file corner=a1 size=6 2x3; shrink=b2,a3; locks rook=b3 king=c2; target=False. Continuation stored: mode=manoeuvre, phase=2, manoeuvre=corner, step=3, track=B, invoker=2.1, three_move=yes.
- Before move 3: connected=False; opposition=True; black_corner=True; cage=none; target=False. Continuation stored: mode=stop, phase=2, track=B, invoker=2.1, three_move=yes.

## Game 3. Rook two files and two ranks from the king

Start: `7k/8/8/8/4K3/8/8/R7 w - - 0 1`. White king e4, white rook a1, black king h8.

The rook on a1 shares neither a rank nor a file with any square next to the king on e4, so 1.2 and 1.3 do not apply. Rule 1.4 then offers six rook moves. The line that follows from the UCI-first choice goes through phase three, including a 3.4 choice of two king moves, then the file track of phase four, and a direct 5.F1 mate. Black begins in the corner and is not in opposition with the White king, so the corner task does not apply on the first move.

Black's policy is the adversarial policy. The rook was not left en prise.

Chess result: checkmate by 5.F1 Rh6# on White move 12.

Instruction compliance for this line: The mating move matches its own 'that is mate' sentence. No instruction-gap, deep-red, exit mismatch, mate-claim failure, or starred multiplicity in this line.

| # | FEN before | Remembered state | Rule | Move | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `7k/8/8/8/4K3/8/8/R7 w - - 0 1` | mode=start | 1.4 | Ra3 (a1a3) | Kg8 (h8g8) |
| 2 | `6k1/8/8/8/4K3/R7/8/8 w - - 2 2` | mode=resume, phase=1, rule=1.1 | 1.2 | Rf3 (a3f3) | Kh7 (g8h7) |
| 3 | `8/7k/8/8/4K3/5R2/8/8 w - - 4 3` | mode=enter, phase=3 | 3.1 | Rf5 (f3f5) | Kh6 (h7h6) |
| 4 | `8/8/7k/5R2/4K3/8/8/8 w - - 6 4` | mode=resume, phase=3, rule=3.1 | 3.4 | Ke5 (e4e5) | Kg6 (h6g6) |
| 5 | `8/8/6k1/4KR2/8/8/8/8 w - - 8 5` | mode=resume, phase=3, rule=3.1 | 3.3 | Ke6 (e5e6) | Kh6 (g6h6) |
| 6 | `8/8/4K2k/5R2/8/8/8/8 w - - 10 6` | mode=resume, phase=3, rule=3.1 | 3.2/1 | Kf6 (e6f6) | Kh7 (h6h7) |
| 7 | `8/7k/5K2/5R2/8/8/8/8 w - - 12 7` | mode=manoeuvre, phase=3, manoeuvre=3.2, step=2, invoker=3.2 | 3.2/2 | Rg5 (f5g5) | Kh6 (h7h6) |
| 8 | `8/8/5K1k/6R1/8/8/8/8 w - - 14 8` | mode=enter, phase=4 | 4.F3 | Kf5 (f6f5) | Kh7 (h6h7) |
| 9 | `8/7k/8/5KR1/8/8/8/8 w - - 16 9` | mode=resume, phase=4, rule=4.F1, track=F, phase4=True rook_lock=g6 king_lock=f7 | 4.F1 | Rg6 (g5g6) | Kh8 (h7h8) |
| 10 | `7k/8/6R1/5K2/8/8/8/8 w - - 18 10` | mode=resume, phase=4, rule=4.F1, track=F, phase4=True rook_lock=g6 king_lock=f7 | 4.F4 | Kf6 (f5f6) | Kh7 (h8h7) |
| 11 | `8/7k/5KR1/8/8/8/8/8 w - - 20 11` | mode=resume, phase=4, rule=4.F1, track=F, phase4=True rook_lock=g6 king_lock=f7 | 4.F2 | Kf7 (f6f7) | Kh8 (h7h8) |
| 12 | `7k/5K2/6R1/8/8/8/8/8 w - - 22 12` | mode=resume, phase=5, rule=5.F1, track=F, phase4=True rook_lock=g6 king_lock=f7 | 5.F1 | Rh6# (g6h6) | — |

Moves with more than one candidate:

- White move 1, rule 1.4: Ra3 (a1a3), Ra4 (a1a4), Ra5 (a1a5), Rd1 (a1d1), Re1 (a1e1), Rf1 (a1f1). Position before the move: connected=False; opposition=False; black_corner=True; cage=none; target=False.
- White move 4, rule 3.4: Ke5 (e4e5), Kf4 (e4f4). Position before the move: connected=True; opposition=False; black_corner=False; cage=area corner=h8 size=12 3x4; shrink=f6,g5; target=False.

Position notes:

- Before move 1: connected=False; opposition=False; black_corner=True; cage=none; target=False. Continuation stored: mode=resume, phase=1, rule=1.1.
- Before move 2: connected=False; opposition=False; black_corner=False; cage=none; target=False. Continuation stored: mode=enter, phase=3.
- Before move 3: connected=True; opposition=False; black_corner=False; cage=area corner=h8 size=18 3x6; shrink=f4,g3; target=False. Continuation stored: mode=resume, phase=3, rule=3.1.
- Before move 4: connected=True; opposition=False; black_corner=False; cage=area corner=h8 size=12 3x4; shrink=f6,g5; target=False. Continuation stored: mode=resume, phase=3, rule=3.1.
- Before move 5: connected=True; opposition=False; black_corner=False; cage=area corner=h8 size=12 3x4; shrink=f6,g5; target=False. Continuation stored: mode=resume, phase=3, rule=3.1.
- Before move 6: connected=True; opposition=False; black_corner=False; cage=area corner=h8 size=12 3x4; shrink=f6,g5; target=False. Continuation stored: mode=manoeuvre, phase=3, manoeuvre=3.2, step=2, invoker=3.2.
- Before move 7: connected=True; opposition=False; black_corner=False; cage=none; target=False. Continuation stored: mode=enter, phase=4.
- Before move 8: connected=True; opposition=True; black_corner=False; cage=one-file corner=h8 size=8 2x4; shrink=g6,h5; locks rook=g6 king=f7; target=False. Continuation stored: mode=resume, phase=4, rule=4.F1, track=F, phase4=True rook_lock=g6 king_lock=f7.
- Before move 9: connected=True; opposition=False; black_corner=False; cage=one-file corner=h8 size=8 2x4; shrink=g6,h5; locks rook=g6 king=f7; target=False. Continuation stored: mode=resume, phase=4, rule=4.F1, track=F, phase4=True rook_lock=g6 king_lock=f7.
- Before move 10: connected=True; opposition=False; black_corner=True; cage=one-file corner=h8 size=6 2x3; shrink=g7,h6; locks rook=g6 king=f7; target=False. Continuation stored: mode=resume, phase=4, rule=4.F1, track=F, phase4=True rook_lock=g6 king_lock=f7.
- Before move 11: connected=True; opposition=False; black_corner=False; cage=one-file corner=h8 size=6 2x3; shrink=g7,h6; locks rook=g6 king=f7; target=False. Continuation stored: mode=resume, phase=5, rule=5.F1, track=F, phase4=True rook_lock=g6 king_lock=f7.
- Before move 12: connected=True; opposition=False; black_corner=True; cage=one-file corner=h8 size=6 2x3; shrink=g7,h6; locks rook=g6 king=f7; target=True. Continuation stored: mode=stop, phase=5, rule=5.F1, track=F, phase4=True rook_lock=g6 king_lock=f7.

## Game 4. Wide one-rank cage on the h-file edge

Start: `8/8/8/8/8/7K/7R/1k6 w - - 0 1`. White king h3, white rook h2, black king b1.

The pieces start connected, with a valid one-rank cage (corner a1, 8×2) that is not the target cage. Phases one, two, and three are skipped. Phase four starts at once, remembers rook lock c2 and king lock b3, and does not recalculate them while the rook walks from h2 to c2 and the king walks from h3 to b3. Black stands on b1, off the cage corner. The edge policy keeps Black oscillating between a1 and b1. The last phase-four move is 4.R2, and 5.R1 then mates on the corner.

Black's policy is the edge policy. No capture of the rook was legal on Black's turn, so the capture preference did not arise. Each reply minimises distance to the nearest corner, which on this edge is the oscillation between a1 and b1.

Chess result: checkmate by 5.R1 Rc1# on White move 12.

Instruction compliance for this line: The mating move matches its own 'that is mate' sentence. No instruction-gap, deep-red, exit mismatch, mate-claim failure, or starred multiplicity in this line.

| # | FEN before | Remembered state | Rule | Move | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/8/8/7K/7R/1k6 w - - 0 1` | mode=start | 4.R1 | Rg2 (h2g2) | Ka1 (b1a1) |
| 2 | `8/8/8/8/8/7K/6R1/k7 w - - 2 2` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R4 | Kg3 (h3g3) | Kb1 (a1b1) |
| 3 | `8/8/8/8/8/6K1/6R1/1k6 w - - 4 3` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R1 | Rf2 (g2f2) | Ka1 (b1a1) |
| 4 | `8/8/8/8/8/6K1/5R2/k7 w - - 6 4` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R4 | Kf3 (g3f3) | Kb1 (a1b1) |
| 5 | `8/8/8/8/8/5K2/5R2/1k6 w - - 8 5` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R1 | Re2 (f2e2) | Ka1 (b1a1) |
| 6 | `8/8/8/8/8/5K2/4R3/k7 w - - 10 6` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R4 | Ke3 (f3e3) | Kb1 (a1b1) |
| 7 | `8/8/8/8/8/4K3/4R3/1k6 w - - 12 7` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R1 | Rd2 (e2d2) | Ka1 (b1a1) |
| 8 | `8/8/8/8/8/4K3/3R4/k7 w - - 14 8` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R4 | Kd3 (e3d3) | Kb1 (a1b1) |
| 9 | `8/8/8/8/8/3K4/3R4/1k6 w - - 16 9` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R1 | Rc2 (d2c2) | Ka1 (b1a1) |
| 10 | `8/8/8/8/8/3K4/2R5/k7 w - - 18 10` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R4 | Kc3 (d3c3) | Kb1 (a1b1) |
| 11 | `8/8/8/8/8/2K5/2R5/1k6 w - - 20 11` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 4.R2 | Kb3 (c3b3) | Ka1 (b1a1) |
| 12 | `8/8/8/8/8/1K6/2R5/k7 w - - 22 12` | mode=resume, phase=5, rule=5.R1, track=R, phase4=True rook_lock=c2 king_lock=b3 | 5.R1 | Rc1# (c2c1) | — |

Position notes:

- Before move 1: connected=True; opposition=False; black_corner=False; cage=one-rank corner=a1 size=16 8x2; shrink=h1,g2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 2: connected=True; opposition=False; black_corner=True; cage=one-rank corner=a1 size=14 7x2; shrink=g1,f2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 3: connected=True; opposition=False; black_corner=False; cage=one-rank corner=a1 size=14 7x2; shrink=g1,f2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 4: connected=True; opposition=False; black_corner=True; cage=one-rank corner=a1 size=12 6x2; shrink=f1,e2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 5: connected=True; opposition=False; black_corner=False; cage=one-rank corner=a1 size=12 6x2; shrink=f1,e2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 6: connected=True; opposition=False; black_corner=True; cage=one-rank corner=a1 size=10 5x2; shrink=e1,d2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 7: connected=True; opposition=False; black_corner=False; cage=one-rank corner=a1 size=10 5x2; shrink=e1,d2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 8: connected=True; opposition=False; black_corner=True; cage=one-rank corner=a1 size=8 4x2; shrink=d1,c2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 9: connected=True; opposition=False; black_corner=False; cage=one-rank corner=a1 size=8 4x2; shrink=d1,c2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 10: connected=True; opposition=False; black_corner=True; cage=one-rank corner=a1 size=6 3x2; shrink=c1,b2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 11: connected=True; opposition=False; black_corner=False; cage=one-rank corner=a1 size=6 3x2; shrink=c1,b2; locks rook=c2 king=b3; target=False. Continuation stored: mode=resume, phase=5, rule=5.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.
- Before move 12: connected=True; opposition=False; black_corner=True; cage=one-rank corner=a1 size=6 3x2; shrink=c1,b2; locks rook=c2 king=b3; target=True. Continuation stored: mode=stop, phase=5, rule=5.R1, track=R, phase4=True rook_lock=c2 king_lock=b3.

## Game 5. Unconnected central kings, long defence

Start: `8/4k3/8/8/R3K3/8/8/8 w - - 0 1`. White king e4, white rook a4, black king e7.

Not connected, and no cage. Phase one connects by 1.3. Phase two builds by 2.2. Phase three shrinks with the king and the rook, including a stretch where the king step leaves no cage and step 2 of 3.2 still has a direction. Phase four is the rank track, with locks f7 and g6 remembered from entry. Phase five waits once, because Black is not in the corner, and the waiting move leaves no cage; the stored mate move is still checkmate. Fifteen White moves is the longest of these five lines. It is one defence, not a bound on every defence.

Black's policy is the same adversarial policy as in game 3. Black's king ran e7–e8–e7–e8–e7–e8–f8–e8–f8–g8–f8–g8–h8–g8–h8. The rook was not captured.

Chess result: checkmate by 5.R2/2 Rf8# on White move 15.

Instruction compliance for this line: The mating move matches its own 'that is mate' sentence. No instruction-gap, deep-red, exit mismatch, mate-claim failure, or starred multiplicity in this line.

| # | FEN before | Remembered state | Rule | Move | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/4k3/8/8/R3K3/8/8/8 w - - 0 1` | mode=start | 1.3 | Rd4 (a4d4) | Ke8 (e7e8) |
| 2 | `4k3/8/8/8/3RK3/8/8/8 w - - 2 2` | mode=enter, phase=2 | 2.2 | Rd5 (d4d5) | Ke7 (e8e7) |
| 3 | `8/4k3/8/3R4/4K3/8/8/8 w - - 4 3` | mode=enter, phase=3 | 3.2/1 | Ke5 (e4e5) | Ke8 (e7e8) |
| 4 | `4k3/8/8/3RK3/8/8/8/8 w - - 6 4` | mode=manoeuvre, phase=3, manoeuvre=3.2, step=2, invoker=3.2 | 3.2/2 | Rd6 (d5d6) | Ke7 (e8e7) |
| 5 | `8/4k3/3R4/4K3/8/8/8/8 w - - 8 5` | mode=resume, phase=3, rule=3.1, invoker=3.2 | 3.3 | Kd5 (e5d5) | Ke8 (e7e8) |
| 6 | `4k3/8/3R4/3K4/8/8/8/8 w - - 10 6` | mode=resume, phase=3, rule=3.1, invoker=3.2 | 3.2/1 | Ke6 (d5e6) | Kf8 (e8f8) |
| 7 | `5k2/8/3RK3/8/8/8/8/8 w - - 12 7` | mode=manoeuvre, phase=3, manoeuvre=3.2, step=2, invoker=3.2 | 3.2/2 | Rd7 (d6d7) | Ke8 (f8e8) |
| 8 | `4k3/3R4/4K3/8/8/8/8/8 w - - 14 8` | mode=enter, phase=4 | 4.R3 | Kd6 (e6d6) | Kf8 (e8f8) |
| 9 | `5k2/3R4/3K4/8/8/8/8/8 w - - 16 9` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6 | 4.R1 | Re7 (d7e7) | Kg8 (f8g8) |
| 10 | `6k1/4R3/3K4/8/8/8/8/8 w - - 18 10` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6 | 4.R4 | Ke6 (d6e6) | Kf8 (g8f8) |
| 11 | `5k2/4R3/4K3/8/8/8/8/8 w - - 20 11` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6 | 4.R4 | Kf6 (e6f6) | Kg8 (f8g8) |
| 12 | `6k1/4R3/5K2/8/8/8/8/8 w - - 22 12` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6 | 4.R1 | Rf7 (e7f7) | Kh8 (g8h8) |
| 13 | `7k/5R2/5K2/8/8/8/8/8 w - - 24 13` | mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6 | 4.R2 | Kg6 (f6g6) | Kg8 (h8g8) |
| 14 | `6k1/5R2/6K1/8/8/8/8/8 w - - 26 14` | mode=resume, phase=5, rule=5.R1, track=R, phase4=True rook_lock=f7 king_lock=g6 | 5.R2/1 | Rf6 (f7f6) | Kh8 (g8h8) |
| 15 | `7k/8/5RK1/8/8/8/8/8 w - - 28 15` | mode=manoeuvre, phase=5, manoeuvre=5.R2, step=2, track=R, invoker=5.R2/1, phase4=True rook_lock=f7 king_lock=g6 | 5.R2/2 | Rf8# (f6f8) | — |

Position notes:

- Before move 1: connected=False; opposition=False; black_corner=False; cage=none; target=False. Continuation stored: mode=enter, phase=2.
- Before move 2: connected=True; opposition=False; black_corner=False; cage=none; target=False. Continuation stored: mode=enter, phase=3.
- Before move 3: connected=True; opposition=False; black_corner=False; cage=area corner=h8 size=20 5x4; shrink=d6,e5; target=False. Continuation stored: mode=manoeuvre, phase=3, manoeuvre=3.2, step=2, invoker=3.2.
- Before move 4: connected=True; opposition=False; black_corner=False; cage=none; target=False. Continuation stored: mode=resume, phase=3, rule=3.1, invoker=3.2.
- Before move 5: connected=True; opposition=True; black_corner=False; cage=area corner=h8 size=15 5x3; shrink=d7,e6; target=False. Continuation stored: mode=resume, phase=3, rule=3.1, invoker=3.2.
- Before move 6: connected=True; opposition=False; black_corner=False; cage=area corner=h8 size=15 5x3; shrink=d7,e6; target=False. Continuation stored: mode=manoeuvre, phase=3, manoeuvre=3.2, step=2, invoker=3.2.
- Before move 7: connected=True; opposition=False; black_corner=False; cage=none; target=False. Continuation stored: mode=enter, phase=4.
- Before move 8: connected=True; opposition=True; black_corner=False; cage=one-rank corner=h8 size=10 5x2; shrink=d8,e7; locks rook=f7 king=g6; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6.
- Before move 9: connected=True; opposition=False; black_corner=False; cage=one-rank corner=h8 size=10 5x2; shrink=d8,e7; locks rook=f7 king=g6; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6.
- Before move 10: connected=True; opposition=False; black_corner=False; cage=one-rank corner=h8 size=8 4x2; shrink=e8,f7; locks rook=f7 king=g6; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6.
- Before move 11: connected=True; opposition=False; black_corner=False; cage=one-rank corner=h8 size=8 4x2; shrink=e8,f7; locks rook=f7 king=g6; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6.
- Before move 12: connected=True; opposition=False; black_corner=False; cage=one-rank corner=h8 size=8 4x2; shrink=e8,f7; locks rook=f7 king=g6; target=False. Continuation stored: mode=resume, phase=4, rule=4.R1, track=R, phase4=True rook_lock=f7 king_lock=g6.
- Before move 13: connected=True; opposition=False; black_corner=True; cage=one-rank corner=h8 size=6 3x2; shrink=f8,g7; locks rook=f7 king=g6; target=False. Continuation stored: mode=resume, phase=5, rule=5.R1, track=R, phase4=True rook_lock=f7 king_lock=g6.
- Before move 14: connected=True; opposition=True; black_corner=False; cage=one-rank corner=h8 size=6 3x2; shrink=f8,g7; locks rook=f7 king=g6; target=True. Continuation stored: mode=manoeuvre, phase=5, manoeuvre=5.R2, step=2, track=R, invoker=5.R2/1, phase4=True rook_lock=f7 king_lock=g6.
- Before move 15: connected=True; opposition=False; black_corner=True; cage=none; target=False. Continuation stored: mode=stop, phase=5, track=R, invoker=5.R2/1, phase4=True rook_lock=f7 king_lock=g6.

## What these lines do not settle

Each line ended in checkmate on a move whose own sentence says it is mate, and the position was checkmate. That is the chess result. The compliance sentence for each line is only that line.

Game 3 is the tied-choice example: six moves at 1.4, and two moves at 3.4. Game 2 is the invalid 2×2 cage and the three-move corner task. Game 4 is the wide edge and the remembered locks. Game 5 is the long defence, a cage that disappears during 3.2, and a waiting move in phase five that also leaves no cage before a mate that still matches its sentence. Game 1 is the immediate corner mate.

No game produced a deep-red ending, a stalemate, an exit mismatch, or a starred rule with zero or several moves. A different Black reply, or a different White choice at move 1 or move 4 of game 3, is outside these five lines.
