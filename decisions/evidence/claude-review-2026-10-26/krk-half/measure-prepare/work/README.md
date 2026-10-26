# KRK half-board: first-reading implementation

Run a game from a FEN (White to move, KRK only):

    python3 krk_method.py --fen "8/8/5k2/8/3R4/8/1K6/8 w - - 0 1" [--black centre|corner|random] [--tie first|last|random|prefer:rank|prefer:file] [--seed N] [--black-script e5d5,...]

List every candidate the method allows at the start, with the selecting rule:

    python3 krk_method.py --fen "R7/8/8/8/3k4/8/8/7K w - - 0 1" --candidates

Regenerate games.md, and run the local checks:

    python3 make_games.py
    python3 checks.py > checks_output.txt

In code, use `krk_method.candidates(board, memory)`. It returns every `Candidate` (move, rule label,
memory after the move, star flag, whether termination is authorised). Where the text leaves the
candidates undetermined, it raises `InstructionGap(rule, reason, fen, memory)`; there is never a
fallback move. Ties among permitted candidates (`--tie`) and Black's replies (`--black`) are
demonstration choices outside the method.
