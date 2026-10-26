Continue the same isolated written-only first-reading review using Gemini 4 Argon HIGH.
Only your own reports, the two original inputs and ordinary chess mechanics are available.
No author source, tests, results or other reviews have been provided.

Your previous turn saved the reading report (and access report if present), but its CLI
result status was ERROR even though the coordinator process exited zero. Preserve those
reports verbatim and disclose that observable termination status in an access addendum;
do not invent a cause. This first-reading stage is not yet complete.

For THIS TURN, implement the independent selector from your recorded reading, with a
small inspection/game driver. Save source files incrementally: write a small scaffold
and helpers first, then each phase; avoid planning the whole implementation in one long
response before any file is saved. The games and usability report will follow in another
turn of this same first stage. Do not run exhaustive measurement or prepare that harness.

Implement every written phase and every rule, with all permitted tied candidates.
Use ordinary python-chess for legal moves. Do not import another method implementation.
Expose the current method memory, the selecting rule, each candidate move, and its
continuation/memory after Black's reply through a documented API or JSON inspection
command so a later generic driver can follow all histories. Preserve remembered squares
and conditions at the times you derived from the text. Distinguish a false condition
from a true condition with no specified legal move in the diagnostics. A gap must remain
a labelled gap; do not invent a playing instruction. Do not silently add safety,
stalemate, progress or tie-breaking filters that the written rule does not contain.

Do only small self-checks sufficient to check your implementation against your own
reading. Do not change the adopted method, fix a reported issue, use the Internet,
delegate, access other conversations, or switch to another model. Stop after saving the
source, its short API/run guide, and the access addendum. Keep the final reply concise.
