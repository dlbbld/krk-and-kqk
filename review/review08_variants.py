"""Measure the review08 instruction experiments. No repository file is changed.

Each experiment is a single edit to a throw-away copy of `src/`, built and
audited over all legal starts. Needs cargo and roughly a minute per experiment.

    python review/review08_variants.py [--root <checkout>] [--only <name>]
"""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
parser.add_argument('--only', action='append', default=None)
options = parser.parse_args()
root = options.root

VALID_CAGE = """    let available = (0..64)
        .filter(|&square| {
            square != queen
                && cage.contains(square)
                && !adjacent(king, square)
                && !queen_hits(queen, square, king)
        })
        .take(2)
        .count();
    (available >= 2).then_some(cage)"""

NO_STALEMATE = """    let mut replies = Vec::new();
    black_moves(king, queen, black, &mut replies);
    (!replies.is_empty()).then_some(cage)"""

NO_CHECK_NO_STALEMATE = """    if queen_hits(queen, black, king) {
        return None;
    }
    let mut replies = Vec::new();
    black_moves(king, queen, black, &mut replies);
    (!replies.is_empty()).then_some(cage)"""

PREPARATION = """                k == king
                    && !adjacent(q, black)
                    && if to_corner {"""

PREPARATION_NO_CHECK = """                k == king
                    && !adjacent(q, black)
                    && !queen_hits(q, black, king)
                    && if to_corner {"""

MARCH = '.filter(|&(k, _)| manhattan(k, black) < manhattan(king, black))'
MARCH_KING_DISTANCE = '.filter(|&(k, _)| chebyshev(k, black) < chebyshev(king, black))'

FOLLOW = """    let queen_moves = cage_moves(king, queen, black, false, legal)
        .iter()
        .filter(|c| knight_distance(c.square, black))
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();"""

FOLLOW_NO_GROWTH = """    let current = valid_cage(king, queen, black).map(|c| c.size()).unwrap_or(i32::MAX);
    let queen_moves = cage_moves(king, queen, black, false, legal)
        .iter()
        .filter(|c| knight_distance(c.square, black) && c.size <= current)
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();"""

CORNER_FINISH = """    if is_corner(black) {
        let final_moves = cage_moves(king, queen, black, true, legal)
            .iter()
            .filter(|c| corner_pair(king, c.square, black).is_some())
            .map(|c| (king, c.square))
            .collect::<Vec<_>>();
        return (Rule::H1, final_moves);
    }"""

CORNER_FINISH_STEP = """    if is_corner(black) {
        // One square straight towards the nearer of the two edges through the corner.
        let (df, dr) = (
            (file_of(queen) - file_of(black)).abs(),
            (rank_of(queen) - rank_of(black)).abs(),
        );
        let towards = |from: i32, target: i32| if from < target { from + 1 } else { from - 1 };
        let destination = if df < dr {
            square_at(towards(file_of(queen), file_of(black)), rank_of(queen))
        } else {
            square_at(file_of(queen), towards(rank_of(queen), rank_of(black)))
        };
        let moves = legal
            .iter()
            .copied()
            .filter(|&(k, q)| k == king && q == destination && df != dr)
            .collect::<Vec<_>>();
        return (Rule::H1, moves);
    }"""

EXPERIMENTS = {
    'no-stalemate': [(VALID_CAGE, NO_STALEMATE)],
    'no-check-no-stalemate': [(VALID_CAGE, NO_CHECK_NO_STALEMATE)],
    'no-check-anywhere': [(VALID_CAGE, NO_CHECK_NO_STALEMATE),
                          (PREPARATION, PREPARATION_NO_CHECK)],
    'march-by-king-distance': [(MARCH, MARCH_KING_DISTANCE)],
    'follow-may-not-enlarge': [(FOLLOW, FOLLOW_NO_GROWTH)],
    'corner-finish-as-a-step': [(CORNER_FINISH, CORNER_FINISH_STEP)],
    'both-simplifications': [(VALID_CAGE, NO_CHECK_NO_STALEMATE),
                             (MARCH, MARCH_KING_DISTANCE)],
}

print(f'{"experiment":26} {"mating starts":>16} {"longest":>8} {"mean":>14}  states')
print(f'{"current instructions":26}', end='', flush=True)


def audit(directory):
    build = subprocess.run(['cargo', 'build', '--release', '--bins'], cwd=directory,
                           capture_output=True, text=True)
    if build.returncode:
        return None, build.stderr.strip().splitlines()[-3:]
    report = subprocess.run([str(directory / 'target/release/kqk_daniel'), 'audit'],
                            capture_output=True, text=True, check=True).stdout
    numbers = {}
    for line in report.splitlines():
        if 'legal starting positions' in line:
            numbers['starts'] = line.split(':')[1].split('legal')[0].strip()
        elif line.startswith('reachable'):
            numbers['states'] = line.split(':')[1].strip()
        elif line.startswith('mean'):
            numbers['mean'] = line.split(':')[1].replace('White moves', '').strip()
        elif line.startswith('longest line'):
            numbers['longest'] = line.split(':')[1].split('White')[0].strip()
            numbers['failing'] = line.rsplit(':', 1)[1].strip()
    return numbers, None


def show(numbers, problem):
    if problem:
        print(f'  BUILD FAILED: {problem}')
        return
    print(f' {numbers["starts"]:>16} {numbers["longest"]:>8} {numbers["mean"]:>14}  '
          f'{numbers["states"]}' + ('' if numbers['failing'] == '0'
                                    else f'  ** {numbers["failing"]} failing **'))


show(*audit(root))

for name, edits in EXPERIMENTS.items():
    if options.only and name not in options.only:
        continue
    print(f'{name:26}', end='', flush=True)
    with tempfile.TemporaryDirectory(prefix='review08-') as area:
        copy = Path(area)
        shutil.copytree(root / 'src', copy / 'src')
        for file in ('Cargo.toml', 'Cargo.lock'):
            shutil.copy(root / file, copy / file)
        source = copy / 'src/kqk.rs'
        text = source.read_text()
        for old, new in edits:
            assert old in text, f'{name}: pattern not found; src/kqk.rs has moved on'
            text = text.replace(old, new)
        text = text.replace('fn manhattan(a: u8, b: u8) -> i32 {',
                            '#[allow(dead_code)]\nfn manhattan(a: u8, b: u8) -> i32 {')
        source.write_text(text)
        show(*audit(copy))
