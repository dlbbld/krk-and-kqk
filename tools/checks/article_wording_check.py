"""Check the approved article wording against the previous move definitions.

This is a local move-set equivalence and document consistency check. It does
not measure whole games or replace an independent instruction-first review.
"""
from collections import Counter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import krk_quarter_instruction_model as quarter
from krk_instruction_chess import legal_starts
from make_instruction_litmus import METHODS, instruction_excerpt
from rule_labels import MAPS


def check_quarter_moves():
    counts = Counter()
    for position in legal_starts():
        if not quarter.connected(position) or not quarter.cage(position):
            continue
        king, rook, _ = position
        if not quarter.one_line(position):
            choices = quarter.phase_three(position)
            if choices and choices[0][1] == 'R4':
                previous = {move for move in quarter.king_moves(position)
                            if quarter.guarded(rook, move[2])}
                assert {move for move, _, _ in choices} == previous, position
                assert len(previous) == 2, position
                counts['3.4'] += 1
        elif not quarter.target_cage(position):
            choices = quarter.phase_four(position)
            if choices and choices[0][1] in ('FR5', 'FF5'):
                cage = quarter.cage(position)
                _, target = quarter.final_targets(position)
                candidates = {move for move in quarter.king_moves(position)
                              if quarter.guarded(rook, move[2])
                              and not quarter.in_block(move[2], cage)}
                nearest = min(quarter.cheb(move[2], target) for move in candidates)
                previous = {move for move in candidates
                            if quarter.cheb(move[2], target) == nearest}
                assert {move for move, _, _ in choices} == previous, position
                assert len(previous) == 1, position
                counts[choices[0][1]] += 1
    assert counts == {'3.4': 1600, 'FR5': 260, 'FF5': 260}, counts
    return dict(counts)


def check_documents():
    for method in METHODS[:3]:
        text = (ROOT / 'docs/methods' / method.source).read_text(encoding='utf-8')
        excerpt = instruction_excerpt(text, method).decode('utf-8')
        assert 'halfmove clock\nis zero' in excerpt
        assert 'within 50 White moves' in excerpt
        assert 'We play White' in excerpt
        assert 'informal judgment' not in excerpt
        assert '## Plan of play' not in excerpt
        assert 'The instructions guarantee' in excerpt
        assert 'are designed so that' not in excerpt
        play = text.split('## Playing instructions\n', 1)[1].split('## Explanations', 1)[0]
        for match in re.finditer(r'(?ms)^- \*\*\d+\.[RF]?\d+ .*?(?=^- \*\*\d+\.|^#{2,4} |\Z)', play):
            body = re.sub(r'^- \*\*[^*]+\*\*', '', match[0])
            body = re.sub(r'(?m)^\*\*(?:Enter if:|Exit state:|Note:|For a .*?|Otherwise.*?)\*\*', '', body)
            # A manoeuvre step begins with its bold heading (2026-11-17).
            body = re.sub(r'(?m)^( +\d+\. )\*\*[^*]+\.\*\* ', r'\1', body)
            assert '**' not in body, (method.key, match[0])
        # Each rule and each manoeuvre step begins with a bold heading: every
        # numbered step of the playing instructions, the corner mating task's
        # included, opens with a name.
        steps = re.findall(r'(?m)^ *\d+\. .*$', play)
        assert all(re.match(r' *\d+\. \*\*[^*]+\.\*\* \S', step) for step in steps), (method.key, steps)
        assert 'Each rule and each manoeuvre step begins with a bold heading' in excerpt.replace('\n', ' ') \
            or not steps, method.key
    half = (ROOT / 'docs/methods/krk-half-board-method.md').read_text(encoding='utf-8')
    assert len(re.findall(r'depth greater\s+than two', half)) == 5
    assert 'depth greater than one' not in half
    assert 'depth one' not in half and 'depth-one' not in half
    assert MAPS['krk-half']['Z2'] == '0.1' and MAPS['krk-half']['Z1'] == '0.2'
    assert half.index('0.1 Stalemate prevention - sharing a file') < half.index('0.2 Stalemate prevention - sharing a rank')
    for old_depth in range(1, 8):
        inclusive_depth = old_depth + 1
        assert (old_depth > 1) == (inclusive_depth > 2)
        for other_depth in range(1, 8):
            assert (old_depth < other_depth) == (inclusive_depth < other_depth + 1)


def main():
    check_documents()
    print('Approved quarter-board move sets agree:', check_quarter_moves())
    print('Inclusive depth comparisons, phase-zero order, rule emphasis and exported scope agree.')


if __name__ == '__main__':
    main()
