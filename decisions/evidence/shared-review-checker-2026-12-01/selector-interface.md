# Selector interface (pilot draft, 2026-12-01)

**An experiment for Daniel's decision. No review procedure uses it yet.**

This is the text a reviewer would receive beside the instructions. It names
no phase, rule, square or remembered fact of any method.

## What you write

One Python module. The `chess` library (python-chess) may supply legal moves
and detect checkmate and stalemate. It must not choose moves.

```python
def start_memory(board):
    """What you remember before White's first move. Any hashable value; None if nothing."""

def decide(board, memory):
    """Every White move the instructions permit in this position with this memory."""

def after_reply(board, token):
    """What you remember once Black has replied. `board` is the position after the reply."""
```

`board` is a `chess.Board` with White's king, White's piece and Black's king.
The memory is yours: put in it whatever the instructions make a player keep
between moves, in any form.

`decide` returns a list with one entry per permitted move:

| Field | Content |
| --- | --- |
| `move` | The move in UCI notation, for example `c5c8`. |
| `rule` | The number of the selecting rule, exactly as the instructions print it. |
| `step` | The number of the move inside an instruction that consists of several moves; otherwise `None`. |
| `one_move` | `True` if the instructions mark this instruction as allowing exactly one move. |
| `expect` | `'reply'` if the text continues after a Black reply; `'mate'` if the text says the move is mate; `'either'` if the text allows both. |
| `token` | Anything you need to work out the memory after Black's reply. It is handed back to `after_reply`. |

Return every move the wording allows, also under an instruction marked as
allowing one move. If two rules select the same move, or the same move can be
continued in two ways, return one entry for each.

If the instructions leave the permitted moves undetermined, return
`{'gap': rule, 'reason': text}`. Do not return a default move.

To report something that is not a missing move, return
`{'options': [...], 'notes': [text, ...]}`.

## What the checker does with it

It starts from every legal position with White to move, follows every entry
and every legal Black reply, and reports for each start the longest line.
A start fails if any branch has a gap, no move, an illegal move, stalemate,
loss of the piece, a stated mate that is not mate, a return to the same board
with the same memory, or a line longer than fifty moves. It also reports,
without failing the start:

- a game that ends where `expect` is `'reply'`;
- an instruction with `one_move` that returned several moves;
- your notes;
- the most occurrences of one board on a single line, for each side to move,
  also when your memory differs between the occurrences.

It never supplies a missing move and never chooses between entries.

## Not in the pilot

- A switch for competing readings of the same sentence.
- A test of each phase's stated exit state.
- A fixed convention for `step` on the first move of a several-move
  instruction; the comparison treats `None` and `1` as equal.
