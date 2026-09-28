# The review process

[../review](../review) holds reviews of this repository.  This folder holds what
was done about them.

One file per review: the findings, how each was **re-derived here independently of
the report**, what changed, and what was checked afterwards.  Verification scripts
written while responding live beside it.

| Response | Review | Outcome |
| --- | --- | --- |
| [review01-response.md](review01-response.md) | [review01](../review/review01.md), of `b22be3c` | findings 1–4 closed; remaining finding-5 summaries corrected in review02's response |
| [review02-response.md](review02-response.md) | [review02](../review/review02.md), of `afc40e0` | stale summaries and audit label corrected; Q1 split into rank-first and file-second instructions at Daniel's request; checks pass |
| [review03-response.md](review03-response.md) | [review03](../review/review03.md), of `e12aaa2` | the state-excess misreading fixed with a measured count; `prose-cmp`'s silent `AXIS` trap closed and the hint property made checkable in-repo; the harness review02 skipped, run |

## The rule of this folder

**A finding is not acted on until it has been re-derived without the report.**
Reading a reviewer's number and editing a document to match it is how a wrong
number survives a review — and in this project two of the claims a review examined
were wrong claims of mine that had already been "checked".

So each response says, for every finding, what was measured here and with what
command, and it says plainly where the response itself rests on a judgement rather
than a measurement.

## Artifacts

- [q1_edge_line_check.py](q1_edge_line_check.py) — Q1's third move, checked with
  python-chess on roots built from the geometry of the shape rather than from
  `krk_multi`.  Run it with `.venv/bin/python review-process/q1_edge_line_check.py`.
