# Selector interface

This file tells you in which form to write your implementation. It is the
same for every method and says nothing about the method you review.

## What you write

One Python file, `selector.py`. The `chess` library (python-chess) may supply
legal moves and detect checkmate and stalemate. It must not choose moves.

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
Use hashable memory whose equal contents compare equal, such as a tuple or a frozen dataclass with hashable fields.

`decide` returns a list with one entry per permitted move:

| Field | Content |
| --- | --- |
| `move` | The move in UCI notation, for example `c5c8`. |
| `rule` | The number of the selecting rule, exactly as the instructions print it. |
| `step` | The number of the move inside an instruction that consists of several moves; otherwise `None`. |
| `one_move` | `True` if the instructions mark this instruction as allowing exactly one move. |
| `expect` | `'reply'` if the text continues after a Black reply; `'mate'` if the text says the move is mate; `'either'` if the text allows both. |
| `token` | Anything you need to work out the memory after Black's reply. It is handed back to `after_reply`. |

For an unmarked instruction, set `one_move` to `False` or omit the field.

Return every move the wording allows, also under an instruction marked as
allowing one move. If two rules select the same move, or the same move can be
continued in two ways, return one entry for each.

If the instructions leave the permitted moves undetermined, return
`{'gap': rule, 'reason': text}`. Do not return a default move.

To report something that is not a missing move, for example an instruction
marked as allowing one move that supplied none, return
`{'options': [...], 'notes': [text, ...]}`.

If you implement a second reading of the same text, save it as a second file,
`selector-<name>.py`, in the same form.

## What happens with it

After you have saved your work, a checker that you do not write starts from
every legal position with White to move, follows every entry and every legal
Black reply, and reports for each start the longest line. A start fails if any
branch has a gap, no move, an illegal move, stalemate, loss of the piece, a
stated mate that is not mate, a return to the same board with the same memory,
a third occurrence of one board with the same side to move, also when your
memory differs between the occurrences, or a line longer than fifty moves. A
failure after one Black reply does not hide what happens after another. It
also reports, without failing the start:

- a game that ends where `expect` is `'reply'`;
- an instruction with `one_move` that returned several moves;
- your notes;
- the most occurrences of one board on a single line, for each side to move.

It never supplies a missing move and never chooses between entries. It does
not follow a line beyond fifty moves. You do not write a measuring or
comparing program.
