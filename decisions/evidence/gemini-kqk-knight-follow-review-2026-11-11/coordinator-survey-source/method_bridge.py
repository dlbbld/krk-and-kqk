"""Inspect outcomes of the frozen Gemini selector without altering candidate sets."""
from functools import cache
from pathlib import Path
import re

from core import ContinuationKind, GapKind, ResumeMode, get_valid_quarter_cage, has_final_cage
import selector

INSTRUCTIONS = Path(__file__).with_name("instructions.md").read_text(encoding="utf-8")


@cache
def rule_text(rule):
    if rule is None:
        return None
    match = re.search(r"^- \*\*" + re.escape(rule) + r"\b.*?(?=^- \*\*|^### |\Z)",
                      INSTRUCTIONS, flags=re.MULTILINE | re.DOTALL)
    return match.group().strip() if match else None


def local_audit(board, memory, selection):
    del board, memory
    candidate_reports = {candidate.continuation_mismatch for candidate in selection.candidates}
    for gap in selection.gaps:
        if gap in candidate_reports:
            continue  # The move-specific audit supplies this report with its witness.
        kind = gap.kind.value
        if gap.kind == GapKind.CONTINUATION_MISMATCH:
            kind = "deep_red"
        yield kind, gap.rule_id, gap.message, gap.quotation or rule_text(gap.rule_id)
    if selection.star_violation and not any(
        gap.kind == GapKind.STAR_UNIQUENESS_VIOLATION for gap in selection.gaps
    ):
        yield ("star_uniqueness_violation", selection.rule_id,
               f"Marked rule supplied {len(selection.candidates)} choices", rule_text(selection.rule_id))


def after_reply_audit(board, memory, candidate, after, successor, successor_memory):
    del memory
    rule = candidate.rule_id
    quote = rule_text(rule)
    if successor is None:
        continuation = candidate.continuation
        mandatory_reply = rule not in ("1.1", "2.1", "4.2")
        if mandatory_reply and not any(after.legal_moves) and candidate.continuation_mismatch is None:
            yield "deep_red", "A required Black reply cannot occur", quote
        if rule in ("3.4", "3.5"):
            expected = "4.1" if has_final_cage(after) else "3.1"
            if continuation.kind != ContinuationKind.CONTINUE_RULE or continuation.target_rule != expected:
                yield "deep_red", f"The post-White cage requires continuing with {expected}", quote
        if candidate.continuation_mismatch is not None:
            gap = candidate.continuation_mismatch
            yield "deep_red", gap.message, gap.quotation or quote
        if rule == "4.2" and not after.is_checkmate() and candidate.continuation_mismatch is None:
            yield "deep_red", "The prescribed mating move does not mate", quote
        if rule == "3.1" and not has_final_cage(after):
            yield "deep_red", "The corner finish move did not create the final cage stated in its note", quote
        if rule not in ("1.1", "2.1") or not after.is_checkmate():
            return
        reached = after
    else:
        reached = successor

    queen_lost = not (reached.queens & reached.occupied_co[True])
    if successor_memory is not None:
        declared = candidate.continuation
        actual_mode = successor_memory.mode
        valid = True
        if declared.kind == ContinuationKind.PROCEED_PHASE:
            valid = actual_mode == ResumeMode.PROCEED_PHASE and successor_memory.target_phase == declared.target_phase
        elif declared.kind == ContinuationKind.CONTINUE_RULE:
            valid = actual_mode == ResumeMode.CONTINUE_RULE and successor_memory.target_rule == declared.target_rule
        elif declared.kind == ContinuationKind.CONDITIONAL_VALID_CAGE_AFTER_BLACK:
            valid_cage = not queen_lost and get_valid_quarter_cage(reached) is not None
            if valid_cage:
                valid = actual_mode == ResumeMode.PROCEED_PHASE and successor_memory.target_phase == declared.target_phase
            else:
                valid = actual_mode == ResumeMode.CONTINUE_RULE and successor_memory.target_rule == declared.fallback_rule
        else:
            valid = False
        if not valid:
            yield "deep_red", f"Actual continuation {successor_memory!r} disagrees with {declared!r}", quote
    cage = get_valid_quarter_cage(reached) if not queen_lost and rule in ("1.1", "2.1") else None
    if rule == "1.1" and cage is None:
        yield "deep_red", "Phase one's valid quarter cage exit is absent", quote
    if rule == "2.1":
        original = get_valid_quarter_cage(board)
        if cage is None or original is None or cage.corner != original.corner or cage.size >= original.size:
            yield "deep_red", "Phase two did not exit with a smaller valid quarter cage of the same corner", quote
    goes_to_four = (successor_memory is not None and successor_memory.mode == ResumeMode.CONTINUE_RULE
                   and successor_memory.target_rule == "4.1" and candidate.phase == 3)
    if goes_to_four and (queen_lost or not has_final_cage(reached)):
        yield "deep_red", "Phase three continued to rule 4.1 without the required final cage", quote


def choose(board, memory):
    return selector.select_move(board, memory)


def advance(post_white, candidate, reply, expected):
    actual, memory = selector.advance_state_after_black_reply(candidate, reply, post_white)
    assert actual.fen() == expected.fen(), (actual.fen(), expected.fen())
    return memory
