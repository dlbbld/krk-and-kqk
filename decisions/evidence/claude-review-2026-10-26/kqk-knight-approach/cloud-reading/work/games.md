# Games

Five complete games produced by the literal implementation (`src/`). Each table row
is one White move: the FEN before it, the method memory used to select it, the
move, the selecting rule, **every** candidate the rule allowed, Black's reply,
and the memory after the reply. "Notes" would show any (*) count other than one,
exit-state failure, instruction gap or DEEP RED continuation mismatch. None
occurred in these five games.

**How the choices were made.** The method never chooses among tied candidates or
for Black. White's tie choice and Black's replies come from fixed reviewer
policies named in each game (defined in `src/play.py`). The starting positions
and policies were picked by hand to exercise:
- phase changes, including phases skipped on entry;
- edges and corners;
- tied choices, including ties broken against progress (Game 2);
- a start next to the corner stalemate squares (Game 3);
- long defence (Games 1 and 4);
- a start inside phase three (Game 5).

**Chess result vs instruction compliance.** All five games end in mate (3 to 14
White moves). No instruction finding was raised during these games. That does
not establish compliance: see reading.md section 4 for findings in single
positions.

Regenerate: `python3 src/make_games.py` (rewrites this file and positions.md).

| Game | Start FEN | White ties | Black | Phases used | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/4k3/8/8/8/3QK3 w - - 0 1` | first | center | P1 -> P2 -> P3 -> P4 | mate after White move 13 (Qg7#) by rule M2 |
| 2 | `8/8/2k5/8/8/5K2/8/Q7 w - - 0 1` | far | corner | P1 -> P2 -> P4 | mate after White move 9 (Qb7#) by rule M2 |
| 3 | `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1` | first | center | P1 -> P3 -> P4 | mate after White move 6 (Qb7#) by rule M2 |
| 4 | `8/8/8/8/8/1k6/8/K1Q5 w - - 0 1` | first | away | P1 -> P3 -> P4 | mate after White move 14 (Qg7#) by rule M2 |
| 5 | `8/8/8/8/8/6K1/7Q/5k2 w - - 0 1` | first | center | P3 -> P4 | mate after White move 3 (Qg2#) by rule M2 |

## Game 1 — centre start, all four main phases

Ordinary start with Black in the centre. Exercises phase one -> two -> three -> four, a seven-way tie in C1, two-way ties in F3, and a king walk (M1) with ties.

- White's choice among tied candidates: first candidate in alphabetical order of destination.
- Black's replies (policy `center`): always capture an unprotected queen; otherwise the move nearest the board centre (king distance to the four centre squares), then the move leaving most free squares, then alphabetical.
- Command: `python3 src/play.py --fen "8/8/8/4k3/8/8/8/3QK3 w - - 0 1" --white first --black center`

Start FEN `8/8/8/4k3/8/8/8/3QK3 w - - 0 1` — White ties: first candidate in alphabetical order of destination; Black: `center`

| # | FEN before White's move | Memory used to select | Move | Rule (phase) | All candidates | Black | Memory after Black's reply | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/4k3/8/8/8/3QK3 w - - 0 1` | phase=-; next=start of method | Qa4 | C1 (P1) | Qa4, Qb3, Qc2, Qd2, Qd3, Qf3, Qg4 | Kd5 | phase=P1; next=proceed to P2 (entry check) |  |
| 2 | `8/8/8/3k4/Q7/8/8/4K3 w - - 2 2` | phase=P1; next=proceed to P2 (entry check) | Qb4 | K1 (P2) | Qb4 | Ke5 | phase=P2; next=proceed to P3 (entry check) |  |
| 3 | `8/8/8/4k3/1Q6/8/8/4K3 w - - 4 3` | phase=P2; next=proceed to P3 (entry check) | Qc4 | F3 (P3) | Qc4 | Kf6 | phase=P3; next=continue with F1 (no entry check) |  |
| 4 | `8/8/5k2/8/2Q5/8/8/4K3 w - - 6 4` | phase=P3; next=continue with F1 (no entry check) | Qd5 | F3 (P3) | Qd5, Qe4 | Kg7 | phase=P3; next=continue with F1 (no entry check) |  |
| 5 | `8/6k1/8/3Q4/8/8/8/4K3 w - - 8 5` | phase=P3; next=continue with F1 (no entry check) | Qe6 | F3 (P3) | Qe6, Qf5 | Kh7 | phase=P3; next=continue with F1 (no entry check) |  |
| 6 | `8/7k/4Q3/8/8/8/8/4K3 w - - 10 6` | phase=P3; next=continue with F1 (no entry check) | Qf6 | F3 (P3) | Qf6 | Kg8 | phase=P3; next=continue with F1 (no entry check) |  |
| 7 | `6k1/8/5Q2/8/8/8/8/4K3 w - - 12 7` | phase=P3; next=continue with F1 (no entry check) | Qe7 | F3 (P3) | Qe7 | Kh8 | phase=P3; next=continue with M1 (no entry check) |  |
| 8 | `7k/4Q3/8/8/8/8/8/4K3 w - - 14 8` | phase=P3; next=continue with M1 (no entry check) | Kd2 | M1 (P4) | Kd2, Ke2, Kf2 | Kg8 | phase=P4; next=continue with M1 (no entry check) |  |
| 9 | `6k1/4Q3/8/8/8/8/3K4/8 w - - 16 9` | phase=P4; next=continue with M1 (no entry check) | Kd3 | M1 (P4) | Kd3, Ke3 | Kh8 | phase=P4; next=continue with M1 (no entry check) |  |
| 10 | `7k/4Q3/8/8/8/3K4/8/8 w - - 18 10` | phase=P4; next=continue with M1 (no entry check) | Ke4 | M1 (P4) | Ke4 | Kg8 | phase=P4; next=continue with M1 (no entry check) |  |
| 11 | `6k1/4Q3/8/8/4K3/8/8/8 w - - 20 11` | phase=P4; next=continue with M1 (no entry check) | Kf5 | M1 (P4) | Kf5 | Kh8 | phase=P4; next=continue with M1 (no entry check) |  |
| 12 | `7k/4Q3/8/5K2/8/8/8/8 w - - 22 12` | phase=P4; next=continue with M1 (no entry check) | Kg6 | M1 (P4) | Kg6 | Kg8 | phase=P4; next=continue with M1 (no entry check) |  |
| 13 | `6k1/4Q3/6K1/8/8/8/8/8 w - - 24 13` | phase=P4; next=continue with M1 (no entry check) | Qg7# | M2 (P4) | Qg7# | — | phase=P4; pending=game should be over (mate claimed) |  |

**Result:** mate after White move 13 (Qg7#) by rule M2. White moves: 13.

## Game 2 — adversarial ties, K2 repositioning, phase three skipped

White's ties are broken against progress (queen or king as far from Black's king as the candidates allow). Black runs to the a8 corner. K1 finds nothing twice, so K2 is used twice; K1 then creates the final cage directly, so phase three is skipped on entry.

- White's choice among tied candidates: candidate farthest (king distance) from Black's king; ties by destination name.
- Black's replies (policy `corner`): always capture an unprotected queen; otherwise the move nearest any corner, then alphabetical.
- Command: `python3 src/play.py --fen "8/8/2k5/8/8/5K2/8/Q7 w - - 0 1" --white far --black corner`

Start FEN `8/8/2k5/8/8/5K2/8/Q7 w - - 0 1` — White ties: candidate farthest (king distance) from Black's king; ties by destination name; Black: `corner`

| # | FEN before White's move | Memory used to select | Move | Rule (phase) | All candidates | Black | Memory after Black's reply | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/2k5/8/8/5K2/8/Q7 w - - 0 1` | phase=-; next=start of method | Qe1 | C1 (P1) | Qa4+, Qa5, Qd1, Qd4, Qe1, Qe5 | Kb7 | phase=P1; next=proceed to P2 (entry check) |  |
| 2 | `8/1k6/8/8/8/5K2/8/4Q3 w - - 2 2` | phase=P1; next=proceed to P2 (entry check) | Qc1 | K2 (P2) | Qc1, Qc3, Qe6 | Ka8 | phase=P2; next=continue with K1 (no entry check) |  |
| 3 | `k7/8/8/8/8/5K2/8/2Q5 w - - 4 3` | phase=P2; next=continue with K1 (no entry check) | Qb1 | K2 (P2) | Qb1, Qb2 | Ka7 | phase=P2; next=continue with K1 (no entry check) |  |
| 4 | `8/k7/8/8/8/5K2/8/1Q6 w - - 6 4` | phase=P2; next=continue with K1 (no entry check) | Qb5 | K1 (P2) | Qb5 | Ka8 | phase=P2; next=proceed to P3 (entry check) |  |
| 5 | `k7/8/8/1Q6/8/5K2/8/8 w - - 8 5` | phase=P2; next=proceed to P3 (entry check) | Kf4 | M1 (P4) | Ke4, Kf4 | Ka7 | phase=P4; next=continue with M1 (no entry check) |  |
| 6 | `8/k7/8/1Q6/5K2/8/8/8 w - - 10 6` | phase=P4; next=continue with M1 (no entry check) | Ke5 | M1 (P4) | Ke5 | Ka8 | phase=P4; next=continue with M1 (no entry check) |  |
| 7 | `k7/8/8/1Q2K3/8/8/8/8 w - - 12 7` | phase=P4; next=continue with M1 (no entry check) | Kd6 | M1 (P4) | Kd6 | Ka7 | phase=P4; next=continue with M1 (no entry check) |  |
| 8 | `8/k7/3K4/1Q6/8/8/8/8 w - - 14 8` | phase=P4; next=continue with M1 (no entry check) | Kc7 | M1 (P4) | Kc7 | Ka8 | phase=P4; next=continue with M1 (no entry check) |  |
| 9 | `k7/2K5/8/1Q6/8/8/8/8 w - - 16 9` | phase=P4; next=continue with M1 (no entry check) | Qb7# | M2 (P4) | Qb7# | — | phase=P4; pending=game should be over (mate claimed) |  |

**Result:** mate after White move 9 (Qb7#) by rule M2. White moves: 9.

## Game 3 — corner start next to a stalemate square, F4 king march

Black starts in the a8 corner with the queen on b6, a knight's move from the corner: not a cage by definition, and phase zero B does not apply because our king does not guard b7. C1's first candidate gives check. Black's reply puts the queen at knight distance, so phase two is skipped. F3 finds nothing and F4 (king march) is used.

- White's choice among tied candidates: first candidate in alphabetical order of destination.
- Black's replies (policy `center`): always capture an unprotected queen; otherwise the move nearest the board centre (king distance to the four centre squares), then the move leaving most free squares, then alphabetical.
- Command: `python3 src/play.py --fen "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1" --white first --black center`

Start FEN `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1` — White ties: first candidate in alphabetical order of destination; Black: `center`

| # | FEN before White's move | Memory used to select | Move | Rule (phase) | All candidates | Black | Memory after Black's reply | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1` | phase=-; next=start of method | Qc6+ | C1 (P1) | Qc6+, Qd6, Qe6, Qf6, Qg6, Qh6 | Ka7 | phase=P1; next=proceed to P2 (entry check) |  |
| 2 | `8/k7/2Q5/1K6/8/8/8/8 w - - 2 2` | phase=P1; next=proceed to P2 (entry check) | Ka4 | F4 (P3) | Ka4, Ka5, Kb4, Kc4, Kc5 | Kb8 | phase=P3; next=continue with F1 (no entry check) |  |
| 3 | `1k6/8/2Q5/8/K7/8/8/8 w - - 4 3` | phase=P3; next=continue with F1 (no entry check) | Qd7 | F3 (P3) | Qd7 | Ka8 | phase=P3; next=continue with M1 (no entry check) |  |
| 4 | `k7/3Q4/8/8/K7/8/8/8 w - - 6 4` | phase=P3; next=continue with M1 (no entry check) | Ka5 | M1 (P4) | Ka5, Kb5 | Kb8 | phase=P4; next=continue with M1 (no entry check) |  |
| 5 | `1k6/3Q4/8/K7/8/8/8/8 w - - 8 5` | phase=P4; next=continue with M1 (no entry check) | Kb6 | M1 (P4) | Kb6 | Ka8 | phase=P4; next=continue with M1 (no entry check) |  |
| 6 | `k7/3Q4/1K6/8/8/8/8/8 w - - 10 6` | phase=P4; next=continue with M1 (no entry check) | Qb7# | M2 (P4) | Qb7# | — | phase=P4; pending=game should be over (mate claimed) |  |

**Result:** mate after White move 6 (Qb7#) by rule M2. White moves: 6.

## Game 4 — long defence along the board, F2 invert on an edge

Black runs away from White's king. The first cage is the large a8 cage; the queen follows with F3 to the h-file edge, F2 turns it inward, and the final cage is at h8. Phase two is skipped because Black's first reply already stands at knight distance.

- White's choice among tied candidates: first candidate in alphabetical order of destination.
- Black's replies (policy `away`): always capture an unprotected queen; otherwise the move farthest from White's king, then nearest the centre, then alphabetical.
- Command: `python3 src/play.py --fen "8/8/8/8/8/1k6/8/K1Q5 w - - 0 1" --white first --black away`

Start FEN `8/8/8/8/8/1k6/8/K1Q5 w - - 0 1` — White ties: first candidate in alphabetical order of destination; Black: `away`

| # | FEN before White's move | Memory used to select | Move | Rule (phase) | All candidates | Black | Memory after Black's reply | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/8/8/1k6/8/K1Q5 w - - 0 1` | phase=-; next=start of method | Qd2 | C1 (P1) | Qd2 | Kc4 | phase=P1; next=proceed to P2 (entry check) |  |
| 2 | `8/8/8/8/2k5/8/3Q4/K7 w - - 2 2` | phase=P1; next=proceed to P2 (entry check) | Qe3 | F3 (P3) | Qe3 | Kd5 | phase=P3; next=continue with F1 (no entry check) |  |
| 3 | `8/8/8/3k4/8/4Q3/8/K7 w - - 4 3` | phase=P3; next=continue with F1 (no entry check) | Qf4 | F3 (P3) | Qf4 | Ke6 | phase=P3; next=continue with F1 (no entry check) |  |
| 4 | `8/8/4k3/8/5Q2/8/8/K7 w - - 6 4` | phase=P3; next=continue with F1 (no entry check) | Qg5 | F3 (P3) | Qg5 | Kf7 | phase=P3; next=continue with F1 (no entry check) |  |
| 5 | `8/5k2/8/6Q1/8/8/8/K7 w - - 8 5` | phase=P3; next=continue with F1 (no entry check) | Qh6 | F3 (P3) | Qh6 | Kg8 | phase=P3; next=continue with F1 (no entry check) |  |
| 6 | `6k1/8/7Q/8/8/8/8/K7 w - - 10 6` | phase=P3; next=continue with F1 (no entry check) | Qf6 | F2 (P3) | Qf6 | Kh7 | phase=P3; next=continue with F1 (no entry check) |  |
| 7 | `8/7k/5Q2/8/8/8/8/K7 w - - 12 7` | phase=P3; next=continue with F1 (no entry check) | Qg5 | F3 (P3) | Qg5 | Kh8 | phase=P3; next=continue with M1 (no entry check) |  |
| 8 | `7k/8/8/6Q1/8/8/8/K7 w - - 14 8` | phase=P3; next=continue with M1 (no entry check) | Ka2 | M1 (P4) | Ka2, Kb2 | Kh7 | phase=P4; next=continue with M1 (no entry check) |  |
| 9 | `8/7k/8/6Q1/8/8/K7/8 w - - 16 9` | phase=P4; next=continue with M1 (no entry check) | Kb3 | M1 (P4) | Kb3 | Kh8 | phase=P4; next=continue with M1 (no entry check) |  |
| 10 | `7k/8/8/6Q1/8/1K6/8/8 w - - 18 10` | phase=P4; next=continue with M1 (no entry check) | Kc4 | M1 (P4) | Kc4 | Kh7 | phase=P4; next=continue with M1 (no entry check) |  |
| 11 | `8/7k/8/6Q1/2K5/8/8/8 w - - 20 11` | phase=P4; next=continue with M1 (no entry check) | Kd5 | M1 (P4) | Kd5 | Kh8 | phase=P4; next=continue with M1 (no entry check) |  |
| 12 | `7k/8/8/3K2Q1/8/8/8/8 w - - 22 12` | phase=P4; next=continue with M1 (no entry check) | Ke6 | M1 (P4) | Ke6 | Kh7 | phase=P4; next=continue with M1 (no entry check) |  |
| 13 | `8/7k/4K3/6Q1/8/8/8/8 w - - 24 13` | phase=P4; next=continue with M1 (no entry check) | Kf7 | M1 (P4) | Kf7 | Kh8 | phase=P4; next=continue with M1 (no entry check) |  |
| 14 | `7k/5K2/8/6Q1/8/8/8/8 w - - 26 14` | phase=P4; next=continue with M1 (no entry check) | Qg7# | M2 (P4) | Qg7# | — | phase=P4; pending=game should be over (mate claimed) |  |

**Result:** mate after White move 14 (Qg7#) by rule M2. White moves: 14.

## Game 5 — start inside phase three, edge and corner h1

Phases zero, one and two are skipped by their entry conditions. F2 inverts the queen from the h-file, which changes the cage from corner a1 to corner h1. Black's replies are forced.

- White's choice among tied candidates: first candidate in alphabetical order of destination.
- Black's replies (policy `center`): always capture an unprotected queen; otherwise the move nearest the board centre (king distance to the four centre squares), then the move leaving most free squares, then alphabetical.
- Command: `python3 src/play.py --fen "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1" --white first --black center`

Start FEN `8/8/8/8/8/6K1/7Q/5k2 w - - 0 1` — White ties: first candidate in alphabetical order of destination; Black: `center`

| # | FEN before White's move | Memory used to select | Move | Rule (phase) | All candidates | Black | Memory after Black's reply | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/8/8/6K1/7Q/5k2 w - - 0 1` | phase=-; next=start of method | Qd2 | F2 (P3) | Qd2 | Kg1 | phase=P3; next=continue with F1 (no entry check) |  |
| 2 | `8/8/8/8/8/6K1/3Q4/6k1 w - - 2 2` | phase=P3; next=continue with F1 (no entry check) | Qe2 | F3 (P3) | Qe2 | Kh1 | phase=P3; next=continue with M1 (no entry check) |  |
| 3 | `8/8/8/8/8/6K1/4Q3/7k w - - 4 3` | phase=P3; next=continue with M1 (no entry check) | Qg2# | M2 (P4) | Qg2# | — | phase=P4; pending=game should be over (mate claimed) |  |

**Result:** mate after White move 3 (Qg2#) by rule M2. White moves: 3.
