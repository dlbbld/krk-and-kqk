"""Relate the frozen author's phase representation to Gemini's raw resumption memory."""
import re

PHASES = {"BuildCage": 1, "ShrinkCage": 2, "ReachFinalCage": 3, "Mate": 4}
RULES = {"1.1", "1.2", "1.3", "2.1", "3.1", "3.2", "3.3", "3.4",
         "3.5", "3.6", "4.1", "4.2"}


def public_label(label):
    number = label.split(" ", 1)[0]
    if number not in RULES:
        raise ValueError(f"Unexpected author rule label {label!r}")
    return number


def compare_memory(independent, author):
    """Check raw phase/continuation correspondences and actual selected phase.

    Start is the independent unscreened entry, while Play::new records the
    already screened phase. The author's BuildCage after 1.2 rechecks startup
    after the reply. Where 1.2 formed a valid cage, that restart implements the
    same conditional advance as Gemini's explicit proceed-to-two. A named
    continuation must still select the named rule's phase after both screens.
    """
    matched = re.fullmatch(r"Queen\(Play \{ phase: ([A-Za-z]+) \}\)", author["memory"])
    if not matched or matched.group(1) not in PHASES:
        return False, "Unknown author phase memory"
    raw_author = PHASES[matched.group(1)]
    actual = {int(choice["rule"].split(".")[0]) for choice in author["candidates"]}
    raw = independent["memory"]
    resolved = independent["phase"]
    if actual != {resolved}:
        return False, f"Author selects phases {sorted(actual)} but independent phase is {resolved}"
    mode, phase, rule, last = (raw["mode"], raw["target_phase"], raw["target_rule"], raw["last_rule_id"])
    if (mode, phase, rule, last) == ("start", 1, None, None):
        if raw_author == resolved:
            return True, "Author precomputes the same initial phase"
    elif mode == "proceed_phase" and rule is None:
        if phase == 2 and last == "1.1" and raw_author == 2:
            return True, "Phase-two entry after cage construction"
        if phase == 2 and last == "1.2" and raw_author == 1 and resolved in (2, 3, 4):
            return True, "Conditional phase-two entry after the author's startup recheck"
        if phase == 3 and last == "2.1" and raw_author == 3:
            return True, "Phase-three entry after one shrink"
    elif mode == "continue_rule" and phase is None:
        if rule == "1.1" and last in ("1.2", "1.3") and raw_author == resolved == 1:
            return True, "Named construction after preparation; author's startup recheck stays in phase one"
        if rule == "3.1" and last in ("3.2", "3.3", "3.4", "3.5", "3.6") and raw_author == resolved == 3:
            return True, "Named phase-three resumption; author's final-cage screen stays in phase three"
        if rule == "4.1" and last in ("3.1", "3.4", "3.5", "4.1") and raw_author == resolved == 4:
            return True, "Phase-four resumption at the first applicable rule"
    return False, f"Unmatched phase/continuation memory {raw!r}, author raw phase {raw_author}"
