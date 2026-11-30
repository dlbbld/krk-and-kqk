"""Check illustrated-game legality, rule labels and complete method memory.

This is a focused example check, not a full-domain measurement or independent
instruction-only AI review. The companion Rust tool links the current library.
"""
import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest, SOURCE_FILES
from rule_labels import number, relabel_runtime_file

EXPECTED = {
    'half': {f'Z{case}.{step}' for case in (1, 2) for step in (1, 2, 3)}
        | {f'B{i}' for i in range(1, 5)}
        | {f'F{axis}{i}' for axis in 'RF' for i in range(1, 8)}
        | {f'F{axis}7.{step}' for axis in 'RF' for step in (2, 3)},
    # Every move under 1.1 or 2.1 is a step of the rare corner start mate
    # (C1.1-C1.3, B1.1-B1.3); 1.1 and 2.1 themselves label no move.
    'quarter': {f'C{i}' for i in range(2, 5)} | {'B2', 'B4'}
        | {f'{rule}.{step}' for rule in ('C1', 'B1') for step in (1, 2, 3)}
        | {'R1', 'R2', 'R2.2', 'R3', 'R4'}
        | {f'F{axis}{i}' for axis in 'RF' for i in (1, 3, 4, 5)}
        | {f'M{axis}{i}' for axis in 'RF' for i in range(1, 3)}
        | {'MR2.2', 'MF2.2'},
    'knight-push': {'C1', 'C2', 'C3', 'A1', 'M1', 'M2'}
        | {f'F{axis}{i}' for axis in 'RF' for i in range(1, 6)}
        | {f'L{i}' for i in range(1, 5)},
    # Since 2026-11-28: 1.4 (C4) and the king's walk 4.2-4.4 (M1, M3, M4); 4.1 is M2.
    'knight-follow': {'Z1', 'C1', 'C2', 'C3', 'C4', 'A1', 'A2', 'M1', 'M2', 'M3', 'M4'}
        | {f'F{i}' for i in range(1, 6)},
    'queen-quarter': {f'B{i}' for i in range(1, 5)} | {'A1', 'R1', 'R2', 'R3', 'R4', 'R5', 'R5.2', 'M1', 'M2'}
        | {f'L{i}' for i in range(1, 5)},
    'queen-half': {f'B{i}' for i in range(1, 5)}
        | {f'F{axis}{i}' for axis in 'RF' for i in range(1, 9)},
}
QUEEN_METHODS = ('knight-push', 'knight-follow', 'queen-quarter', 'queen-half')


def method_of(name):
    """The guide method of an illustrated PGN, from its file name."""
    for prefix, method in (('kqk-knight-follow', 'knight-follow'), ('kqk-knight-push', 'knight-push'),
                           ('kqk-quarter', 'queen-quarter'), ('kqk-half', 'queen-half'),
                           ('krk-quarter', 'quarter'), ('krk-half', 'half')):
        if name.startswith(prefix):
            return method
    raise ValueError(f'no guide method for {name}')
EXPECTED = {method: {number(method, rule) for rule in rules}
            for method, rules in EXPECTED.items()}


def approved_runtime_match(name, original, current):
    """Keep provenance strict across approved changes the guides do not use.

    The allowances below belong to games once pinned to earlier commits: KRK
    and Knight Push games, where Knight Push calls only KQK quarter phase four
    and never the KQK half-board. The KQK quarter-board and half-board games
    added on 2026-11-15 are pinned to a commit whose sources equal the current
    ones, so no allowance applies to them. The quarter-board king-target
    adoption changes phase-three memory as well as reduction_moves; its exact
    whole-file pair is retained below. Its finishing code is unchanged.
    Earlier scoped body changes retain their exact before/after identities.
    """
    # Approved 2026-11-17 naming follow-up. Normalize exact quoted labels,
    # preserving the original source pins and all move-selection code.
    step_renames = {
        'src/krk/half.rs': {
            '0.1(1) Prepare corner push': '0.1(1) Prepare rook waiting move',
            '0.2(1) Prepare corner push': '0.2(1) Prepare rook waiting move',
            '0.1(2) Corner push': '0.1(2) Rook waiting move',
            '0.2(2) Corner push': '0.2(2) Rook waiting move',
            '2.R5(1) Refusal wait': '2.R5(1) Rook waiting move',
            '2.F5(1) Refusal wait': '2.F5(1) Rook waiting move',
            '2.R5(2) Refusal mate': '2.R5(2) File mate',
            '2.F5(2) Refusal mate': '2.F5(2) Rank mate',
        },
        'src/krk/quarter.rs': {
            # Approved 2026-11-28: the heading of 1.2; no move changed.
            '1.2 Build the quarter cage': '1.2 Connect with a valid quarter cage',
            '2.2 Build with the rook': '2.2 Build a valid quarter cage',
            '1.1(1) Prepare corner push': '1.1(1) Prepare rook waiting move',
            '2.1(1) Prepare corner push': '2.1(1) Prepare rook waiting move',
            '1.1(2) Corner push': '1.1(2) Rook waiting move',
            '2.1(2) Corner push': '2.1(2) Rook waiting move',
            '3.2 Shrink with king and rook': '3.2 King to shrink target',
            '3.2(2) Restore the quarter cage': '3.2(2) Shrink with rook',
            '5.R2 Wait and mate': '5.R2 Rook waiting move',
            '5.F2 Wait and mate': '5.F2 Rook waiting move',
            '5.R2(2) Mate': '5.R2(2) Rank mate',
            '5.F2(2) Mate': '5.F2(2) File mate',
        },
    }
    for old, new in step_renames.get(name, {}).items():
        original = original.replace('"'+new+'"', '"'+old+'"')
        current = current.replace('"'+new+'"', '"'+old+'"')
    # Approved 2026-11-16 article display edits. Normalize only these exact
    # label/comment strings before the existing pinned-source comparison.
    replacements = {}
    if name == 'src/krk/half.rs':
        # Approved 2026-11-17 step names: only these six label strings changed.
        for enum, number, old_title, new_title in (
                ('TrapStep', '0.2(1)', 'Stalemate prevention - sharing a rank', 'Prepare corner push'),
                ('TrapWait', '0.2(2)', 'Stalemate prevention wait', 'Corner push'),
                ('TrapMate', '0.2(3)', 'Stalemate prevention mate', 'File mate'),
                ('TrapStepF', '0.1(1)', 'Stalemate prevention - sharing a file', 'Prepare corner push'),
                ('TrapWaitF', '0.1(2)', 'Stalemate prevention wait', 'Corner push'),
                ('TrapMateF', '0.1(3)', 'Stalemate prevention mate', 'Rank mate')):
            replacements[f'Self::{enum} => "{number} {new_title}"'] = f'Self::{enum} => "{number} {old_title}"'
        for enum, old_number, new_number in (
                ('TrapStep', '0.1(1)', '0.2(1)'), ('TrapWait', '0.1(2)', '0.2(2)'),
                ('TrapMate', '0.1(3)', '0.2(3)'), ('TrapStepF', '0.2(1)', '0.1(1)'),
                ('TrapWaitF', '0.2(2)', '0.1(2)'), ('TrapMateF', '0.2(3)', '0.1(3)')):
            replacements[f'Self::{enum} => "{new_number} '] = f'Self::{enum} => "{old_number} '
        replacements['/// Internal open-side depth and north-facing orientation on the requested axis.\n'
                     '/// The written KRK half-board depth includes the rook line and is this value + 1.\n'
                     '/// Keep this shared representation for callers, including experimental variants.'] = (
                     '/// Cage depth and its north-facing orientation on the requested axis.')
    elif name == 'src/krk/quarter.rs':
        replacements = {'"3.3 King waiting move"': '"3.3 Move aside"',
                        'the rook cage lock square"': 'the final rook target"',
                        'the king cage lock square"': 'the final king target"'}
    elif name == 'src/bin/support/cli.rs':
        replacements = {
            'TrapStepF, TrapWaitF, TrapMateF, TrapStep, TrapWait, TrapMate':
            'TrapStep, TrapWait, TrapMate, TrapStepF, TrapWaitF, TrapMateF'}
    if name in ('src/krk/half.rs', 'src/krk/quarter.rs'):
        replacements['#playing-instructions`'] = '#how-to-play`'
    elif name == 'src/kqk/knight_follow.rs':
        replacements['#playing-instructions`'] = '#instructions`'
    for new, old in replacements.items():
        original = original.replace(new, old)
        current = current.replace(new, old)
    if original == current:
        return True
    if name in APPROVED_FILES and (
            hashlib.sha256(original.encode()).hexdigest(),
            hashlib.sha256(current.encode()).hexdigest()) in APPROVED_FILES[name]:
        return True
    if name not in APPROVED_BODIES:
        return False
    first, last, before_sha, after_sha = APPROVED_BODIES[name][:4]
    def split(text):
        start=text.find(first)
        end=text.find(last,start)
        return None if start<0 or end<0 else (text[:start],text[start:end],text[end:])
    old,new=split(original),split(current)
    return bool(old and new and old[0]==new[0] and old[2]==new[2]
                and hashlib.sha256(old[1].encode()).hexdigest()==before_sha
                and hashlib.sha256(new[1].encode()).hexdigest()==after_sha)


# Exact LF whole-file identities after public label translation. This permits
# only the retained historical source and the exact adopted source, never an
# arbitrary edit to a controller the guides do not call.
APPROVED_FILES = {
    # 2026-11-01 cleanup: only the public RULES listing order changed.
    'src/kqk/knight_follow.rs': {
        ('6cacd3b7d1eeba7852e3778c40509c1db50a7d66bb7722ace85c05144f05096a',
         '6406c8a5a3e33652d827c91915f3d55298e35a32144b73e42018df812acc3d09'),
        # Approved 3.4 Restore / 3.5 Follow / 3.6 Wait split (fe49cb3).
        # The KRK and Knight Push games pinned to the original commit do not
        # call Knight Follow. Keep their pin; accept this exact file only.
        ('6cacd3b7d1eeba7852e3778c40509c1db50a7d66bb7722ace85c05144f05096a',
         'db7ee088fb2b1872222efb7327e55ae267e9b1b829991ef37ac2d1b856c5b680'),
    },
    'src/kqk/quarter.rs': {
        ('35193815082490dee3ed2358d34736c80792a562b67acfe92dc3d6946a7df55b',
         '21b3df6ad4886bcbaa0ac4267c1cee7ab6574ddae5e9751cd6f6a587a40ab9a1'),
        # Same adopted playing code, with the two stale comments refreshed.
        ('35193815082490dee3ed2358d34736c80792a562b67acfe92dc3d6946a7df55b',
         '1261d435eed7e19d8a530e156b815a3759d0dfde0ed6d6f887964d38dd9a7053'),
    },
}

# 2026-11-16: exact adopted active-method changes at 93b68a6. Frozen
# games keep their source pins; every move is still replayed below.
APPROVED_FILES.setdefault('src/krk/half.rs', set()).update({
    ('e1be93b32a96bfd3a1910df8d44d3c129f3fd43ea0bdde7873f9633ad68ef5e4',
     'c2973861118e10462b950bb976a69f620c04ef671f8f4b2196baee3f41aaf3ab'),
})
APPROVED_FILES.setdefault('src/krk/quarter.rs', set()).update({
    ('1f9a4ecb356e63021ef0c8e072d5f6088ca3240ded463a29c147bf0f55e4f0c9',
     '8809952dd1d70e5b08a06ce3b524a33dfacd316445d1a7767a78bd55a1d695bf'),
})
APPROVED_FILES.setdefault('src/kqk/knight_follow.rs', set()).update({
    ('06102cfb206685573e3e5a7361a8ac55ca65b020c4c1d6ca28f57386cff8ccaf',
     '20ceae1da1a994e0b2d6a27ab9ae8de8dd4b1037dbdfa19101ccbb059fd50307'),
})

# 2026-11-17: named steps of the quarter-board corner mating task (f3d1549).
# The moves are unchanged; the controller remembers which rule started the
# task and prints the step's number and name. Frozen games keep their pins.
APPROVED_FILES.setdefault('src/krk/quarter.rs', set()).update({
    ('1f9a4ecb356e63021ef0c8e072d5f6088ca3240ded463a29c147bf0f55e4f0c9',
     'e70b8826b2c91f9c3c1a71cb764badff6edcccdc8e682232d328f480445b34ae'),
})
APPROVED_FILES.setdefault('src/bin/support/measurement.rs', set()).update({
    ('bdf2488c53ee6cd7e8617eb35cebb3bf017beba302ffccf359876e0c1822f236',
     '963bdfecb0a03502cfa1b5cb043988ac3f380ca0d9c1e64a36ae79e07b7f4034'),
})
APPROVED_FILES.setdefault('src/bin/support/cli.rs', set()).update({
    ('a7db441727a23a4f040d573989a27b25c7fe64d790a8e1636427d0f5d060283e',
     '110fc2962012732a2cb357c1283a7421d6d5300ca6a7b382b3b9c1ccd22f4625'),
})

# 2026-11-23: Knight Follow's support mating square, one per corner (9e03d17).
# Only the Knight Follow games call this file, and they are re-pinned to that
# commit. Games of the other methods keep their pins; accept this exact file.
APPROVED_FILES.setdefault('src/kqk/knight_follow.rs', set()).update({
    ('06102cfb206685573e3e5a7361a8ac55ca65b020c4c1d6ca28f57386cff8ccaf',
     '3e54e2ad9f11e02d8561195746324d517f2bb69d0d674d0f9b96011a4adcf776'),
    ('20ceae1da1a994e0b2d6a27ab9ae8de8dd4b1037dbdfa19101ccbb059fd50307',
     '3e54e2ad9f11e02d8561195746324d517f2bb69d0d674d0f9b96011a4adcf776'),
})

# 2026-11-24: Knight Follow's 3.4 Restore and 3.5 Follow merged into 3.4 Follow
# (1f9a719); the moves are unchanged. Only the Knight Follow games call this
# file, and they are re-pinned to that commit together with the KRK games that
# shared their pin. Games of the other methods keep their pins; accept this
# exact file.
APPROVED_FILES.setdefault('src/kqk/knight_follow.rs', set()).update({
    ('06102cfb206685573e3e5a7361a8ac55ca65b020c4c1d6ca28f57386cff8ccaf',
     'f0e9dd5c9759ed2e22b347a1bf61701cec452c5042550513547f6381bbf87c86'),
    ('20ceae1da1a994e0b2d6a27ab9ae8de8dd4b1037dbdfa19101ccbb059fd50307',
     'f0e9dd5c9759ed2e22b347a1bf61701cec452c5042550513547f6381bbf87c86'),
})

# 2026-11-25: Knight Follow has the corner mate as phase zero and establishes
# knight distance in phase two (b18c781). Only the Knight Follow games call
# this file, and they are re-pinned to that commit together with the KRK games
# that shared their pin. Games of the other methods keep their pins; accept
# this exact file.
APPROVED_FILES.setdefault('src/kqk/knight_follow.rs', set()).update({
    ('06102cfb206685573e3e5a7361a8ac55ca65b020c4c1d6ca28f57386cff8ccaf',
     'e42eb07d4eaea8f8eec0eccbb17aeb90419f2fb5c25f2bc768c35c91fa7970f9'),
    ('20ceae1da1a994e0b2d6a27ab9ae8de8dd4b1037dbdfa19101ccbb059fd50307',
     'e42eb07d4eaea8f8eec0eccbb17aeb90419f2fb5c25f2bc768c35c91fa7970f9'),
    ('6cacd3b7d1eeba7852e3778c40509c1db50a7d66bb7722ace85c05144f05096a',
     'e42eb07d4eaea8f8eec0eccbb17aeb90419f2fb5c25f2bc768c35c91fa7970f9'),
})

# name: (body start, body end, LF SHA-256 before, after, negative-control edit).
# 2026-11-28: KRK half-board 1.2 Reach the edge (9bce7c7). The three
# half-board games whose moves changed are re-pinned to that commit. Every
# other game keeps its original pin, and each of its moves is still replayed
# below. Accept this exact file.
APPROVED_FILES.setdefault('src/krk/half.rs', set()).update({
    ('c2973861118e10462b950bb976a69f620c04ef671f8f4b2196baee3f41aaf3ab',
     '54f42c2de3fecef453f246237b5386f930646d828db790b097201612d683ce02'),
    ('e1be93b32a96bfd3a1910df8d44d3c129f3fd43ea0bdde7873f9633ad68ef5e4',
     '54f42c2de3fecef453f246237b5386f930646d828db790b097201612d683ce02'),
})

# 2026-11-30: the programs follow the fixed instructions (da3bf72, and
# 2db6041 for the order of the quarter-board rule listing). KRK quarter-board
# has new labels for 1.1, 2.1, 3.3 and 3.4 and reads and lists its two king
# rules of phase three in document order; no move changed. Knight Follow has
# the phase-one rules 1.2 to 1.4 and the phase-four rules 4.1 to 4.4. All KRK
# and Knight Follow games are re-pinned to 2db6041. The games of the frozen
# methods keep their pins and call neither file; accept these exact files.
APPROVED_FILES.setdefault('src/krk/quarter.rs', set()).update({
    ('1f9a4ecb356e63021ef0c8e072d5f6088ca3240ded463a29c147bf0f55e4f0c9',
     'bcc44826c5644628af47709201b05c4446849e4378e4f9f28bcf9a4b2a3007d1'),
})
APPROVED_FILES.setdefault('src/kqk/knight_follow.rs', set()).update({
    ('06102cfb206685573e3e5a7361a8ac55ca65b020c4c1d6ca28f57386cff8ccaf',
     '669cc65bcf37ca055f551fe2b0749b0f30df1d323a70bf09e2c8e3d64e3c9514'),
})

APPROVED_BODIES = {
    'src/kqk/quarter.rs': ('fn reduction_moves(', '\n/// Finishing row',
                           'c66195c8ba92dd6201fdbc35f63afb06595b88133f3312a4b060fce618a9ac07',
                           '2326e3ae5bf1746655c142f29c2523833a9d023cba09dadb7f1ea720727f2353',
                           ('q == diagonal', 'q != diagonal')),
    'src/kqk/half.rs': ('fn play_cage(', '\n/// The queen is a knight',
                        'fc73c0dd21bd9eb43e6b90d518ca965745aba6f260939c8ad64b6342be992bda',
                        '4101796074f338d8e29ddb8ffdafdcbf5e6d19e5f9b7a5f57ecf75b43684b47b',
                        ('if knight_trap(close_square, b)', 'if !knight_trap(close_square, b)')),
}

def inspect(half_only=False):
    pattern = 'krk-half-illustrated-*.pgn' if half_only else '*-illustrated-*.pgn'
    paths = sorted((ROOT / 'docs/methods/examples').glob(pattern))
    expected = {'half': EXPECTED['half']} if half_only else EXPECTED
    lines, coverage, games, commits = [], defaultdict(set), [], {}
    current_source = source_digest()
    for path in paths:
        with path.open(encoding='utf-8') as stream:
            game = chess.pgn.read_game(stream)
            assert chess.pgn.read_game(stream) is None
        assert game and not game.errors
        method = method_of(path.name)
        commits.setdefault(game.headers['SourceCommit'], set()).add(game.headers['Source'])
        board = game.board()
        assert board.is_valid() and board.turn == chess.WHITE
        assert board.halfmove_clock == 0
        expected_piece = chess.QUEEN if method in QUEEN_METHODS else chess.ROOK
        assert len(board.piece_map()) == 3 and len(board.pieces(expected_piece, chess.WHITE)) == 1
        moves, rules = [], []
        for node in game.mainline():
            move = node.move
            assert move in board.legal_moves, (path.name, move.uci())
            if board.turn == chess.WHITE:
                match = re.search(r'\[%rule ([\w.()]+)\]', node.comment)
                assert match, (path.name, 'missing rule annotation')
                rule = match[1]
                assert rule in EXPECTED[method], (path.name, rule)
                rules.append(rule)
                coverage[method].add(rule)
            else:
                assert not board.is_capture(move), (path.name, 'Black captures the mating piece')
            board.push(move)
            assert not board.is_repetition(3) and not board.is_fifty_moves()
            moves.append(move.uci())
        assert board.is_checkmate()
        assert int(game.headers['WhiteMoveCount']) == len(rules)
        lines.append('\t'.join((method, game.headers['FEN'], ','.join(moves), ','.join(rules))))
        games.append({'file': path.name, 'method': method, 'white_moves': len(rules), 'rules': rules})
    assert coverage == expected, {m: sorted(expected[m] - coverage[m]) for m in expected}
    # Original provenance stays pinned. Require exact equality after public
    # relabelling, except the explicitly hashed function bodies the guides do not use.
    # The current linked controllers are independently replayed below.
    for commit, identities in commits.items():
        raw = subprocess.check_output(['git', 'archive', commit, *SOURCE_FILES], cwd=ROOT)
        digest = 0xcbf29ce484222325
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            for name in SOURCE_FILES:
                original = archive.extractfile(name).read().replace(b'\r\n', b'\n')
                for byte in original:
                    digest = ((digest ^ byte) * 0x100000001b3) & 0xffffffffffffffff
                before=relabel_runtime_file(name, original.decode('utf-8'))
                current=(ROOT/name).read_text(encoding='utf-8')
                assert approved_runtime_match(name,before,current),name
                if before!=current:
                    # Negative controls: neither an extra change outside the
                    # approved body nor an arbitrary body edit is accepted.
                    assert not approved_runtime_match(name,before,current+'\n// unapproved change\n')
                    if name in APPROVED_BODIES:
                        first,_,_,_,(was,becomes)=APPROVED_BODIES[name]
                        start=current.index(first)
                        altered=current[:start]+current[start:].replace(was,becomes,1)
                    elif name == 'src/bin/support/cli.rs':
                        # Reordering the listing does not permit replacing a rule.
                        altered=current.replace('TrapStepF, TrapWaitF, TrapMateF',
                                                'TrapMateF, TrapWaitF, TrapMateF', 1)
                    elif name == 'src/bin/support/measurement.rs':
                        # The accepted label call does not permit swapping its pieces.
                        altered=current.replace('labelled_moves(state.king, state.piece, state.black)',
                                                'labelled_moves(state.king, state.black, state.piece)', 1)
                    else:
                        # Exact whole-file allowances must still reject a
                        # playing guard change inside the otherwise accepted file.
                        altered=current.replace('if !legal_wtm(', 'if legal_wtm(', 1)
                    assert altered!=current
                    assert not approved_runtime_match(name,before,altered)
        assert identities == {f'{digest:016x}'}, (commit, identities, 'incorrect original provenance')
    return lines, {'runtime_source_identity': current_source, 'games': games,
                   'coverage': {m: sorted(r) for m, r in coverage.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controller', type=Path, required=True)
    parser.add_argument('--method', choices=['krk-half-board'], help='check only the half-board companion')
    parser.add_argument('--output', type=Path, default=ROOT / 'target/illustrated-guides-check.json')
    args = parser.parse_args()
    lines, result = inspect(half_only=args.method == 'krk-half-board')
    binary = args.controller.resolve()
    replay = subprocess.run([str(binary)], input='\n'.join(lines)+'\n', text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+result['runtime_source_identity']+'\n'), 'stale controller library'
    # A false rule annotation must be rejected, not accepted because the move wins.
    parts = lines[0].split('\t'); labels = parts[3].split(','); labels[0] = 'WrongRule'
    parts[3] = ','.join(labels)
    rejected = subprocess.run([str(binary)], input='\t'.join(parts)+'\n', text=True, capture_output=True)
    assert rejected.returncode != 0, 'negative control accepted a false rule label'
    result.update(passed=True, controller_output=replay.stdout.strip(), false_rule_control_rejected=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(replay.stdout.strip())
    print('Covered rule and step labels: ' +
          ', '.join(f'{method}: {len(rules)}' for method, rules in result['coverage'].items()))
    print('All games are legal mates without a repetition or fifty-move draw; false-label control rejected.')


if __name__ == '__main__':
    main()
